import gc
import time

import machine
import network
import uasyncio as asyncio
import ujson
from display_manager import DisplayManager
from ssd1306 import SSD1306_I2C

from apps import ENABLED_APPS


class AppManager:
    """系統核心協程調度器與生命週期管理中心。

    負責初始化硬體資源（I2C, OLED, 按鍵, 電池 ADC），裝載且派發背景與前端應用程式，
    並於主循環中統一分發事件與渲染畫面。
    """

    EXIT_THRESHOLD_MS = 3000

    def __init__(self) -> None:
        """初始化 AppManager 實例。

        包含讀取設定檔 (`config.json`)、初始化 OLED 與硬體引腳，並建立狀態變數以待後續裝載 App。
        """
        # 1. 讀取配置
        try:
            with open("config.json") as f:
                self.config = ujson.load(f)
            self.debug = self.config.get("boot", {}).get("debug", False)
        except:
            self.config = {}
            self.debug = False

        from common import init_logger

        init_logger(self.debug)

        # 2. 硬體初始化
        # SDA=21, SCL=22 是 ESP32 的預設 I2C 引腳
        try:
            i2c = machine.I2C(0, scl=machine.Pin(22), sda=machine.Pin(21))
            self.display = SSD1306_I2C(128, 64, i2c)
        except Exception as e:
            print("[SYS] Display init failed:", e)
            self.display = None

        self.btn_left = machine.Pin(16, machine.Pin.IN, machine.Pin.PULL_UP)
        self.btn_right = machine.Pin(17, machine.Pin.IN, machine.Pin.PULL_UP)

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

        # 3. 周邊硬體設備管理 (DeviceManager)
        try:
            from device_manager import DeviceManager
            self.device = DeviceManager()
        except Exception as e:
            print("[SYS] DeviceManager init failed:", e)
            self.device = None

        # 4. 應用程式管理
        # 已實例化的 App 字典：{app_id: app_instance}。
        # 僅包含開機就實例化的背景 App，以及數到第一次被用戶選擇的 UI App。
        self.apps: dict = {}
        # 選單類別列表：僅存放 App 類別（Class），不實例化。
        # 選單渲染時改讀 .name / .icon 類別屬性，不需建立物件。
        self.all_apps_list: list = []
        # 背景 App 的 app_id 集合，用於判斷妆出時是否应销毁實例。
        self._bg_app_ids: set = set()
        self.current_app = None
        self.menu_index = 0
        self.in_menu = True
        self.bg_tasks = []

    def log(self, *args) -> None:
        """全域日誌輸出擴充方法。

        將呼叫轉送至 `common.log` 以確保所有系統與應用的輸出格式一致。

        Args:
            *args: 欲印出的日誌訊息（多個物件會以空格連接）。
        """
        from common import log as common_log

        common_log(*args)

    def read_battery_pct(self) -> int | None:
        """讀取 LOLIN D32 電量百分比（雙層防抖）

        層次 1 ― EMA 平滑：
          對 ADC 原始值做指數移動平均，alpha = 1/16。
          公式：ema = (raw + 15 * ema) // 16
          相當於 RC 低通濾波器，有效平均樣本數約為 8 次，可將標準差降低約 2.8 倍。

        層次 2 ― 遲滯區間（Hysteresis）：
          只有新展示值與上次展示值相差 >= _BAT_HYST（預設 3%）才更新。
          電池圖示每個像素約代表 6.25% 電量，加入 3% 的遲滯帶相當於正負 0.5 像素的死區，
          對於邊界雜訊的跳動具有極佳的防抖效果。

        硬體說明：
          - ADC 腳位: GPIO 35（板載，無需外接元件）
          - 分壓器: 100kΩ / 100kΩ，真實電壓 ÷ 2 後進入 ADC
          - 計算公式: voltage = (ema / 4095) * 3.3 * 2
          - LiPo 範圍: 3.0V（耗盡） ~ 4.1V（滿電）

        Returns:
            int | None: 電量百分比 0~100，若 ADC 尚未初始化則回傳 None。
        """
        _BAT_HYST = 3  # 閾值：差值超過此值才更新展示
        BAT_V_MAX = 4.1  # 滿電電壓
        BAT_V_MIN = 3.0  # 空電電壓

        if not self._bat_adc:
            return None
        try:
            # 展開迴圈避免產生 generator 垃圾
            v1 = self._bat_adc.read()
            v2 = self._bat_adc.read()
            v3 = self._bat_adc.read()
            v4 = self._bat_adc.read()
            raw = (v1 + v2 + v3 + v4) // 4

            if self._bat_ema is None:
                self._bat_ema = raw  # 首次讀取直接初始化
            else:
                self._bat_ema = (raw + 15 * self._bat_ema) // 16

            # 電壓與百分比轉換
            voltage = (self._bat_ema / 4095) * 3.3 * 2
            new_pct = max(0, min(100, int((voltage - BAT_V_MIN) / (BAT_V_MAX - BAT_V_MIN) * 100)))

            if (
                self._bat_pct_cached is None
                or abs(new_pct - self._bat_pct_cached) >= _BAT_HYST
            ):
                self._bat_pct_cached = new_pct

            return self._bat_pct_cached
        except Exception as e:
            self.log(f"Battery read error: {e}")
            return None

    def get_app(self, app_id: str):
        """根據應用程式 ID 取得其實例。

        Args:
            app_id (str): 應用程式標識符，例如 'wifiapp' 或 'pomodoroapp'。

        Returns:
            BaseApp | None: 對應的應用程式實例，若尚無實例或不存在則回傳 None。
        """
        # 避免在高頻輪詢中因字串分配 (`.replace`, `.lower`) 產生垃圾
        if "_" in app_id or not app_id.islower():
            app_id = app_id.replace("_", "").lower()
        return self.apps.get(app_id)

    async def _init_apps(self) -> None:
        """實例化背景 App 並啟動背景任務；其餘 App 僅登記類別至選單列表。

        架構設計：
          - 登記於 config 中的 background_apps：開機立即實例化，並啟動 on_background_loop。
          - UI App：僅將類別存入 all_apps_list，待用戶首次選擇時才實例化。
        """
        raw_bg_ids = self.config.get("boot", {}).get("background_apps", [])
        bg_app_ids = set(str(i).lower().replace("_", "") for i in raw_bg_ids)
        # HACK: config 中可能寫 wifi_app、ws_app（帶 _app 後綴）
        # Class 名則標準化為 wifiapp、wsapp，因此須雙向匹配。
        bg_app_ids_no_suffix = set(i.replace("app", "") for i in bg_app_ids)

        self._bg_app_ids = set()  # 實際成功實例化的背景 app_id

        self.log("Target Background Apps:", bg_app_ids)

        for app_class in ENABLED_APPS:
            app_id = app_class.__name__.lower().replace("_", "")
            # 將類別加入選單列表（不實例化）
            self.all_apps_list.append(app_class)

            if (
                app_id in bg_app_ids
                or app_id.replace("app", "") in bg_app_ids_no_suffix
            ):
                # 背景 App → 開機實例化
                try:
                    app_inst = app_class(self)
                    self.apps[app_id] = app_inst
                    self._bg_app_ids.add(app_id)
                    self.log(f"[Eager] Loaded BG: {app_id}")

                    task = asyncio.create_task(
                        self._safe_task(app_inst.on_background_loop(), f"BG_{app_id}")
                    )
                    self.bg_tasks.append(task)
                except Exception as e:
                    self.log(f"Failed to init BG app {app_class}: {e}")
            else:
                # UI App → 僅登記類別，延遲實例化
                self.log(f"[Lazy] Registered UI: {app_id}")

    async def _safe_task(self, coro, name: str) -> None:
        """包裝協程以捕獲並記錄異常，避免單個任務崩潰導致整個系統死機。

        Args:
            coro: 欲執行的協程物件。
            name (str): 任務或應用的名稱識別碼，用於日誌追蹤。
        """
        try:
            await coro
        except Exception as e:
            print(f"[CRITICAL] Task {name} crashed: {e}")

    async def launch_app(self, app_class_or_inst) -> None:
        """切換並啟動特定的應用程式。

        處理舊應用的退出與新應用的 on_start 週而復始。若傳入的是未被實例化的 App 類別，
        則於此處動態實例化並快取。

        Args:
            app_class_or_inst (type | BaseApp): 目標應用程式的類別或實例。
        """
        # 判斷傳入的是類別還是實例
        if isinstance(app_class_or_inst, type):
            # 傳入類別 → 檢查是否已有實例，沒有則建立
            app_class = app_class_or_inst
            app_id = app_class.__name__.lower().replace("_", "")
            if app_id not in self.apps:
                self.log(f"[Lazy] Instantiating: {app_id}")
                try:
                    app_inst = app_class(self)
                    self.apps[app_id] = app_inst
                except Exception as e:
                    self.log(f"Failed to instantiate {app_class}: {e}")
                    return
            app_inst = self.apps[app_id]
        else:
            # 傳入實例（背景 App 已實例化）
            app_inst = app_class_or_inst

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
            app_inst._loop_task = asyncio.create_task(
                self._safe_task(app_inst.on_loop(), app_inst.name)
            )
            self.log(f"App {app_inst.name} is now active.")
        except Exception as e:
            self.log(f"Launch error: {e}")
            self.in_menu = True
            self.current_app = None

    async def exit_to_menu(self) -> None:
        """關閉當前前台應用程式並退回系統主選單。

        對於非背景常駐的應用程式，將在退出後銷毀實例並強制觸發垃圾回收 (GC) 以釋放記憶體。
        """
        self.log("Returning to menu")
        if self.current_app:
            exiting_app = self.current_app
            app_id = exiting_app.__class__.__name__.lower().replace("_", "")
            await exiting_app.stop()
            self.current_app = None

            # 若從未背景常駐 App 退出，销毁實例以釋放記憶體
            if app_id not in self._bg_app_ids and app_id in self.apps:
                self.log(f"[GC] Destroying UI app instance: {app_id}")
                del self.apps[app_id]
                gc.collect()
                self.log(f"[GC] Free mem after collect: {gc.mem_free()} bytes")

        self.in_menu = True

    async def _dispatch_button_event(self, pin_id: int, is_long_press: bool) -> None:
        """統一分發按鍵事件至系統或當前活動應用程式。

        Args:
            pin_id (int): 觸發事件的硬體引腳編號。
            is_long_press (bool): 是否為長按事件。
        """
        self.log(f"Event: Pin {pin_id}, Long: {is_long_press}")

        # 1. 系統級攔截：腳位 16 (左按鈕) 長按退出 App
        if pin_id == 16 and is_long_press and not self.in_menu:
            self.log("System: Exit App triggered")
            await self.exit_to_menu()
            return

        # 2. 菜單模式邏輯
        if self.in_menu:
            if not is_long_press:  # 菜單短按
                if pin_id == 16:  # Left (向左選擇)
                    if self.all_apps_list:
                        self.menu_index = (self.menu_index - 1) % len(
                            self.all_apps_list
                        )
                elif pin_id == 17:  # Right (向右選擇)
                    if self.all_apps_list:
                        self.menu_index = (self.menu_index + 1) % len(
                            self.all_apps_list
                        )
            else:  # 菜單長按
                if pin_id == 17:  # Right (長按進入)
                    if self.all_apps_list:
                        await self.launch_app(self.all_apps_list[self.menu_index])
            return

        # 3. App 內邏輯：將事件傳遞給當前 App
        if self.current_app:
            self.current_app.handle_input(pin_id, is_long_press)

    async def input_monitor(self) -> None:
        """精確的按鍵監控迴圈 (支持多引腳長短按偵測)。

        透過非同步輪詢監控硬體引腳狀態，內建軟體防抖邏輯，並根據觸發長度判定短按/長按後調用對應的處理。
        """
        DEBOUNCE_MS = 50
        LONG_PRESS_MS = 1000

        # 配置要監控的引腳
        monitored_pins_list = ((16, self.btn_left), (17, self.btn_right))

        # 狀態字典: { pin_id: { "start_time": 0, "active": False, "long_triggered": False } }
        states = {
            pid: {"start_time": 0, "active": False, "long_triggered": False}
            for pid, _ in monitored_pins_list
        }

        while True:
            now = time.ticks_ms()

            # 使用固定的 tuple 列表避免每 20ms 產生 dict.items() 與 iterator 垃圾
            for pid, pin_obj in monitored_pins_list:
                st = states[pid]
                is_pressed = pin_obj.value() == 0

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

    async def render_loop(self) -> None:
        """主選單渲染循環（針對 0.96吋雙色 OLED 最佳化）。

        雙色分區佈局：
          ┌────────────────────────────┐  row 0
          │ [W]    HH:MM    [S]  [B]   │  黃色區 (row 0-15) 狀態與時間欄
          ├────────────────────────────┤  row 15
          │                            │
          │ [ICON] [  ICON  ] [ICON]   │  藍色區 (row 16-63)
          │          App 名稱          │  卡片式選單，兩側顯示相鄰的小圖標
          │                            │
          └────────────────────────────┘  row 63
        """
        dm = DisplayManager(self.display) if self.display else None
        app_count = 0

        # 快取變數：避免每 100ms 重複分配字串與 tuple (time.localtime())
        last_minute = -1
        cached_time_str = ""

        while True:
            if self.in_menu and dm:
                dm.clear()

                # ── 黃色頂欄（row 0-15）：時間 + 連線狀態 ──
                current_min = time.time() // 10
                if current_min != last_minute:
                    lt = time.localtime()
                    cached_time_str = f"{lt[3]:02d}:{lt[4]:02d}"
                    last_minute = current_min

                wifi = self.get_app("wifiapp")
                ws = self.get_app("wsapp")

                # Wi-Fi 狀態直接問硬體網卡，即使 WifiApp 沒被加載或已銷毀也能正確顯示
                wlan = network.WLAN(network.STA_IF)
                w_con = wlan.isconnected()

                # WebSocket 狀態依賴 App 實例（沒加載 = 物理上不可能連線）
                s_con = ws.is_connected if ws else False
                bat_pct = self.read_battery_pct()

                # 連接中動效：App 存在但尚未連線 → 顯示動畫
                w_ing = (not w_con) and (wifi is not None)
                s_ing = (not s_con) and w_con and (ws is not None)
                dm.draw_status_bar(
                    w_con,
                    s_con,
                    cached_time_str,
                    bat_pct,
                    wifi_connecting=w_ing,
                    ws_connecting=s_ing,
                )

                # ── 藍色主內容區（row 16-63）：卡片式選單 ──
                apps = self.all_apps_list
                app_count = len(apps)
                if app_count:
                    # 1. 計算索引
                    curr_idx = self.menu_index
                    prev_idx = (curr_idx - 1) % app_count
                    next_idx = (curr_idx + 1) % app_count

                    curr_app = apps[curr_idx]
                    prev_app = apps[prev_idx]
                    next_app = apps[next_idx]

                    # 2. 繪製兩側縮小圖標 (16x16)
                    dm.draw_icon(
                        (
                            prev_app.icon_small
                            if hasattr(prev_app, "icon_small")
                            else prev_app.icon
                        ),
                        14,
                        28,
                    )
                    dm.draw_icon(
                        (
                            next_app.icon_small
                            if hasattr(next_app, "icon_small")
                            else next_app.icon
                        ),
                        98,
                        28,
                    )

                    # 3. 繪製中央卡片遮罩與邊框 (36x36 圓角框)
                    card_x, card_y, card_size = 46, 18, 36
                    # 黑色填滿圓角矩形，產生「擋住」後層的效果
                    dm.draw_fill_round_rect(card_x, card_y, card_size, card_size, 4, 0)
                    # 白色圓角邊框
                    dm.draw_round_rect(card_x, card_y, card_size, card_size, 4, 1)

                    # 4. 繪製中央主圖標 (24x24)
                    # 若 App 尚未升級 24x24，則暫時繪製 16x16 並居中
                    if hasattr(curr_app, "icon") and len(curr_app.icon) > 32:
                        dm.draw_icon(curr_app.icon, 52, 24, 24, 24)
                    else:
                        dm.draw_icon(curr_app.icon, 56, 28, 16, 16)

                    # 5. 繪製 App 名稱 (取代原先的 n/m)
                    dm.draw_text_centered(curr_app.name, 56)

                dm.commit()

            # 印出當前剩餘的 RAM (單位：Bytes)
            # import gc
            # gc.collect()
            # print(f"Free RAM: {gc.mem_free()} bytes")

            await asyncio.sleep_ms(100)

    async def run(self) -> None:
        """啟動系統的主執行入口。

        依序作動應用程式掛載、狀態裝配，並發起並行的按鍵與渲染主迴圈。
        """
        print("[SYS] Starting Service...")
        await self._init_apps()
        await asyncio.gather(self.input_monitor(), self.render_loop())


def main() -> None:
    """MicroPython 開機主進入點。

    啟動並捕捉 asyncio 事件循環中發生的嚴重錯誤，發生異常時自動觸發硬體重啟以確保設備穩定。
    """
    manager = AppManager()
    try:
        asyncio.run(manager.run())
    except Exception as e:
        print("[SYS] Main loop error:", e)
        machine.reset()


if __name__ == "__main__":
    main()
