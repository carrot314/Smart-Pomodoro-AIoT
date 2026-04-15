import time

import machine
import uasyncio as asyncio
import ujson
from display_manager import DisplayManager
from ssd1306 import SSD1306_I2C

from apps import ENABLED_APPS


class AppManager:
    EXIT_THRESHOLD_MS = 3000

    def __init__(self):
        # 1. 讀取配置
        try:
            with open("config.json") as f:
                self.config = ujson.load(f)
            self.debug = self.config.get("boot", {}).get("debug", False)
        except:
            self.config = {}
            self.debug = False

        # 2. 硬體初始化
        # SDA=21, SCL=22 是 ESP32 的預設 I2C 引腳
        try:
            i2c = machine.I2C(0, scl=machine.Pin(22), sda=machine.Pin(21))
            self.display = SSD1306_I2C(128, 64, i2c)
        except Exception as e:
            print("[SYS] Display init failed:", e)
            self.display = None

        self.btn_next = machine.Pin(13, machine.Pin.IN, machine.Pin.PULL_UP)
        self.btn_select = machine.Pin(4, machine.Pin.IN, machine.Pin.PULL_UP)

        # LOLIN D32 電量 ADC：GPIO 35，板載 100k/100k 分壓器
        # 電池電壓 ÷ 2 後輸入 ADC，需 ATTN_11DB 以支援最高 ~3.3V 輸入範圍
        try:
            self._bat_adc = machine.ADC(machine.Pin(35))
            self._bat_adc.atten(machine.ADC.ATTN_11DB)
        except Exception as e:
            print("[SYS] Battery ADC init failed:", e)
            self._bat_adc = None

        # 電池讀取雙層防抖狀態
        # _bat_ema: ADC 原始値的指數移動平均 (EMA)
        # _bat_pct_cached: 最近一次更新展示的電量
        self._bat_ema: int | None = None
        self._bat_pct_cached: int | None = None

        # 3. 應用程式管理
        self.apps = {}  # {app_id: app_instance}
        self.all_apps_list = []
        self.current_app = None
        self.menu_index = 0
        self.in_menu = True
        self.bg_tasks = []

    def log(self, *args):
        if self.debug:
            print("[SYS DEBUG]", *args)

    def read_battery_pct(self) -> int | None:
        """讀取 LOLIN D32 電量百分比（雙層防抖）

        層次 1 ― EMA 平滑：
          對 ADC 原始値做指數移動平均，alpha = 1/16。
          公式：ema = (raw + 15 * ema) // 16
          相當於RC滞波，有效風頻總和數 \u2248 8次樣本，標準差降低 \u22482.8倍。

        層次 2 ― 滞d串閘值（Hysteresis）：
          只有新展示値與上次展示値相差 >= _BAT_HYST（預設 3%）才更新。
          電池圖示每像素 = 6.25%，滞d串帶 3% 等於每個分界加上凉，5像素的死區，
          對押界雜訊有效防抖。

        硬體說明：
          - ADC 腳位: GPIO 35（板載，無需外接元件）
          - 分壓器: 100kΩ / 100kΩ，電壓 ÷ 2 後進入 ADC
          - 計算公式: voltage = (ema / 4095) * 3.3 * 2
          - LiPo 範圍: 3.0V（耗盡） ~ 4.2V（滿電）

        Returns:
            int | None: 電量百分比 0~100，ADC 未初始化時回傳 None
        """
        _BAT_HYST = 3  # 滞d串閾値：差値晋過此値才更新展示
        if not self._bat_adc:
            return None
        try:
            # 取 4 次平均降低單次讀取的砍波
            raw = sum(self._bat_adc.read() for _ in range(4)) // 4

            # 層次 1：EMA 平滑 (alpha = 1/16, 整數運算，對 MicroPython 友好)
            if self._bat_ema is None:
                self._bat_ema = raw           # 首次讀取直接初始化
            else:
                self._bat_ema = (raw + 15 * self._bat_ema) // 16

            # 電壓與百分比轉換
            voltage = (self._bat_ema / 4095) * 3.3 * 2
            new_pct = max(0, min(100, int((voltage - 3.0) / (4.2 - 3.0) * 100)))

            # 層次 2：滞d串閘值（首次錯過，往後只有差値 >= _BAT_HYST 才更新）
            if self._bat_pct_cached is None or abs(new_pct - self._bat_pct_cached) >= _BAT_HYST:
                self._bat_pct_cached = new_pct

            return self._bat_pct_cached
        except Exception as e:
            self.log(f"Battery read error: {e}")
            return None

    def get_app(self, app_id):
        return self.apps.get(app_id.replace("_", "").lower())

    async def _init_apps(self):
        """實例化 App 並啟動背景任務"""
        raw_bg_ids = self.config.get("boot", {}).get("background_apps", [])
        bg_app_ids = [str(i).lower().replace("_", "") for i in raw_bg_ids]
        
        self.log("Target Background Apps:", bg_app_ids)

        for app_class in ENABLED_APPS:
            try:
                app_inst = app_class(self)
                app_id = app_class.__name__.lower().replace("_", "")
                self.apps[app_id] = app_inst
                self.all_apps_list.append(app_inst)
                self.log(f"Loaded: {app_id}")

                if app_id in bg_app_ids or app_id.replace("app", "") in bg_app_ids:
                    self.log(f"Starting background loop for {app_id}")
                    task = asyncio.create_task(self._safe_task(app_inst.on_background_loop(), f"BG_{app_id}"))
                    self.bg_tasks.append(task)
            except Exception as e:
                self.log(f"Failed to init app {app_class}: {e}")

    async def _safe_task(self, coro, name):
        """包裝協程以捕獲異常，防止整個系統崩潰"""
        try:
            await coro
        except Exception as e:
            print(f"[CRITICAL] Task {name} crashed: {e}")

    async def launch_app(self, app_inst):
        """切換 App 邏輯"""
        self.log(f"Launching {app_inst.name}...")
        try:
            if self.current_app:
                await self.current_app.stop()

            self.in_menu = False
            self.current_app = app_inst
            
            if self.display:
                dm = DisplayManager(self.display)
                dm.clear()
                # 黃色頂欄：App 名稱置中
                dm.draw_header_centered(app_inst.name[:10])
                # 藍色區：Loading 動畫提示
                dm.draw_text_centered("Loading...", 36)
                dm.commit()

            await app_inst.on_start()
            app_inst._loop_task = asyncio.create_task(self._safe_task(app_inst.on_loop(), app_inst.name))
            self.log(f"App {app_inst.name} is now active.")
        except Exception as e:
            self.log(f"Launch error: {e}")
            self.in_menu = True
            self.current_app = None

    async def exit_to_menu(self):
        self.log("Returning to menu")
        if self.current_app:
            await self.current_app.stop()
            self.current_app = None
        self.in_menu = True

    async def _dispatch_button_event(self, pin_id, is_long_press):
        """統一分發按鍵事件"""
        self.log(f"Event: Pin {pin_id}, Long: {is_long_press}")
        
        # 1. 系統級攔截：腳位 4 長按退出 App
        if pin_id == 4 and is_long_press and not self.in_menu:
            self.log("System: Exit App triggered")
            await self.exit_to_menu()
            return

        # 2. 菜單模式邏輯
        if self.in_menu:
            if not is_long_press:  # 菜單目前僅響應短按
                if pin_id == 13:   # Next
                    if self.all_apps_list:
                        self.menu_index = (self.menu_index + 1) % len(self.all_apps_list)
                elif pin_id == 4:  # Select
                    if self.all_apps_list:
                        await self.launch_app(self.all_apps_list[self.menu_index])
            return

        # 3. App 內邏輯：將事件傳遞給當前 App
        if self.current_app:
            self.current_app.handle_input(pin_id, is_long_press)

    async def input_monitor(self):
        """精確的按鍵監控 (支持多引腳長短按偵測)"""
        DEBOUNCE_MS = 50
        LONG_PRESS_MS = 3000
        
        # 配置要監控的引腳
        monitored_pins = {
            13: self.btn_next,
            4: self.btn_select
        }
        
        # 狀態字典: { pin_id: { "start_time": 0, "active": False, "long_triggered": False } }
        states = {pid: {"start_time": 0, "active": False, "long_triggered": False} for pid in monitored_pins}

        while True:
            now = time.ticks_ms()
            
            for pid, pin_obj in monitored_pins.items():
                st = states[pid]
                is_pressed = (pin_obj.value() == 0)
                
                if is_pressed:
                    if not st["active"]:
                        # 初次按下
                        st["start_time"] = now
                        st["active"] = True
                        st["long_triggered"] = False
                    elif not st["long_triggered"]:
                        # 檢查是否達到長按閾值
                        duration = time.ticks_diff(now, st["start_time"])
                        if duration >= LONG_PRESS_MS:
                            st["long_triggered"] = True
                            await self._dispatch_button_event(pid, is_long_press=True)
                else:
                    if st["active"]:
                        # 按鈕放開
                        duration = time.ticks_diff(now, st["start_time"])
                        if not st["long_triggered"] and duration >= DEBOUNCE_MS:
                            # 觸發短按
                            await self._dispatch_button_event(pid, is_long_press=False)
                        
                        # 重置狀態
                        st["active"] = False
                        st["long_triggered"] = False

            await asyncio.sleep_ms(20)

    async def render_loop(self):
        """主選單渲染循環（針對 0.96吋雙色 OLED 最佳化）

        雙色分區佈局：
          ┌────────────────────────────┐  row 0
          │ [W]    HH:MM    [S]        │  黃色區 (row 0-15) 狀態欄
          ├────────────────────────────┤  row 15
          │                            │
          │      [  ICON  ]            │  藍色區 (row 16-63)
          │       App 名稱             │  圖標 + 名稱 + 導航提示
          │    < (1/N) >               │
          └────────────────────────────┘  row 63
        """
        dm = DisplayManager(self.display) if self.display else None
        app_count = 0

        while True:
            if self.in_menu and dm:
                dm.clear()

                # ── 黃色頂欄（row 0-15）：時間 + 連線狀態 ──
                lt = time.localtime()
                time_str = f"{lt[3]:02d}:{lt[4]:02d}"
                wifi = self.get_app("wifiapp")
                ws = self.get_app("wsapp")
                w_con = wifi.is_connected if wifi else False
                s_con = ws.is_connected if ws else False
                bat_pct = self.read_battery_pct()

                # 連接中動效：App 存在但尚未連線 → 顯示動畫
                # WS 僅在 WiFi 已就緒後才算「正在嘗試連接」，否則只是靜態等待
                w_ing = (not w_con) and (wifi is not None)
                s_ing = (not s_con) and w_con and (ws is not None)
                dm.draw_status_bar(w_con, s_con, time_str, bat_pct,
                                   wifi_connecting=w_ing, ws_connecting=s_ing)

                # ── 藍色主內容區（row 16-63）：選單 ──
                apps = self.all_apps_list
                app_count = len(apps)
                if app_count:
                    app = apps[self.menu_index]

                    # 圖標：16x16，藍色區頂部置中 (y=18)
                    dm.draw_icon(app.icon, 56, 18)

                    # App 名稱：置中，圖標下方 (y=38)
                    dm.draw_text_centered(app.name, 38)

                    # 頁碼與導航箭頭 (y=54，位於藍色區底部)
                    page_str = f"{self.menu_index + 1}/{app_count}"
                    dm.draw_text("<", 2, 54)
                    dm.draw_text_centered(page_str, 54)
                    dm.draw_text(">", 118, 54)

                dm.commit()
            
            # 印出當前剩餘的 RAM (單位：Bytes)
            # import gc
            # gc.collect()
            # print(f"Free RAM: {gc.mem_free()} bytes")
            
            await asyncio.sleep_ms(100)

    async def run(self):
        print("[SYS] Starting Service...")
        await self._init_apps()
        await asyncio.gather(self.input_monitor(), self.render_loop())


def main():
    manager = AppManager()
    try:
        asyncio.run(manager.run())
    except Exception as e:
        print("[SYS] Main loop error:", e)
        machine.reset()

if __name__ == "__main__":
    main()
