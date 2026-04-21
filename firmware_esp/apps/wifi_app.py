import time

import machine
import network
import ntptime
import uasyncio as asyncio
import ujson
from base_app import BaseApp
from display_manager import DisplayManager


class WifiApp(BaseApp):
    # 配置常量
    CHECK_INTERVAL_MS = 10000

    # 類別屬性：供選單在未實例化時讀取
    name = "Wi-Fi"
    icon = bytearray(
        [
            0x00, 0x00, 0x00, 0x00, 0xFF, 0x00, 0x03, 0xFF, 0xC0, 
            0x0F, 0xFF, 0xF0, 0x1E, 0x00, 0x78, 0x3C, 0x00, 0x1C, 
            0x78, 0x00, 0x0E, 0xE0, 0xFF, 0x07, 0x03, 0xFF, 0xC0, 
            0x07, 0x01, 0xE0, 0x0E, 0x00, 0xF0, 0x1C, 0x00, 0x38, 
            0x00, 0x7E, 0x00, 0x00, 0xFF, 0x00, 0x01, 0x81, 0x80, 
            0x03, 0x00, 0xC0, 0x00, 0x00, 0x00, 0x00, 0x18, 0x00, 
            0x00, 0x3C, 0x00, 0x00, 0x7E, 0x00, 0x00, 0x3C, 0x00, 
            0x00, 0x18, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
        ]
    )
    icon_small = bytearray(
        [
            0x00, 0x00, 0x07, 0xE0, 0x1F, 0xF8, 0x38, 0x1C,
            0x60, 0x06, 0x03, 0xC0, 0x0F, 0xF0, 0x1C, 0x38,
            0x08, 0x10, 0x01, 0x80, 0x03, 0xC0, 0x02, 0x40,
            0x00, 0x00, 0x01, 0x80, 0x01, 0x80, 0x00, 0x00,
        ]
    )

    def __init__(self, manager):
        super().__init__(manager)
        self.wlan = network.WLAN(network.STA_IF)
        self.wlan.active(True)
        self.ip = "0.0.0.0"
        self.ssid = ""
        self.is_connected = False
        self._local_bg_task = None
        self.ntp_done = False

    def _sync_ntp_time(self):
        if self.ntp_done:
            return  # 如果對過了就直接跳出

        ntptime.host = "tw.pool.ntp.org"
        
        try:
            self.log("正在從 NTP 獲取時間...")
            # 1. 取得 NTP 伺服器的 UTC 時間戳 (這不會改變 ESP32 的時鐘)
            # ntptime.time() 回傳的是從 2000-01-01 開始的 UTC 秒數
            t = ntptime.time() 
            
            # 2. 加上台灣時區偏移量 (UTC+8 = 28800 秒)
            UTC_OFFSET = 8 * 60 * 60
            local_time_sec = t + UTC_OFFSET
            
            # 3. 將秒數轉換為 tuple 格式：(年, 月, 日, 時, 分, 秒, 星期, 一年中的第幾天)
            tm = time.localtime(local_time_sec)
            
            # 4. 手動設定 ESP32 的 RTC 時鐘
            # RTC.datetime() 需要的格式是：(年, 月, 日, 星期(0-6), 時, 分, 秒, 毫秒)
            # 注意 time.localtime 的星期是 0-6 (週一到週日)
            # 但 RTC.datetime 需要的星期格式其實不太會影響 time() 的計算，我們照填
            machine.RTC().datetime((tm[0], tm[1], tm[2], tm[6], tm[3], tm[4], tm[5], 0))
            
            self.ntp_done = True
            self.log("NTP 同步完成 (已儲存為 UTC+8)！")
            
            # 測試印出目前 ESP32 內部時間
            current_time = time.localtime()
            formatted_time = f"{current_time[0]:04d}-{current_time[1]:02d}-{current_time[2]:02d} {current_time[3]:02d}:{current_time[4]:02d}:{current_time[5]:02d}"
            self.log(f"系統時間已設為: {formatted_time}")
            
        except Exception as e:
            self.log(f"NTP 同步失敗: {e}，下次重試。")

    async def on_start(self):
        """當 App 進入前台時調用"""
        app_id = self.__class__.__name__.lower().replace("_", "")
        # 如果 WifiApp 不是背景常駐，也就是它是被「懶加載」叫出來的
        if app_id not in self.manager._bg_app_ids:
            self.log("UI-only mode detected: Starting connection task.")
            self._local_bg_task = asyncio.create_task(self.on_background_loop())

    async def on_stop(self):
        """當 App 退到後台或準備被銷毀時調用"""
        if self._local_bg_task:
            self.log("UI-only mode: Cancelling connection task.")
            self._local_bg_task.cancel()
            self._local_bg_task = None
            
        # 若需要也可以徹底斷開連線，但通常保留硬體狀態讓使用者手動決定
        # self.wlan.disconnect()

    async def on_background_loop(self) -> None:
        """背景維護 Wi-Fi 連線邏輯

        修復說明：
          原實作在 _connect_from_config() 成功後，仍會進入
          CHECK_INTERVAL_MS (10s) 的 sleep，導致 is_connected
          要等下次迴圈才更新，造成顯示延遲高達 10+ 秒。

          修正後：_connect_from_config() 成功即立即更新狀態，
          讓 render_loop 在 100ms 內就能反映最新連線狀態。
        """
        self.log("BG Task Started")
        while True:
            connected = self.wlan.isconnected()

            if not connected:
                if self.is_connected:
                    self.log("Wi-Fi Lost, reconnecting...")
                self.is_connected = False

                # BUG FIX: 成功後立即更新 is_connected，不等下次輪詢
                success = await self._connect_from_config()
                if success and self.wlan.isconnected():
                    self.is_connected = True
                    self.ip = self.wlan.ifconfig()[0]
                    self.log(f"Wi-Fi Connected: {self.ip}")
                    self._sync_ntp_time()
            else:
                if not self.is_connected:
                    self.log("Wi-Fi Connected.")
                    self.is_connected = True
                    self.ip = self.wlan.ifconfig()[0]
                    # ↓↓↓ 補上這行，處理斷線後自動恢復連線的情況 ↓↓↓
                    self._sync_ntp_time() 
                
                # 下面這兩行如果是已經連線狀態，其實不需要一直重複賦值，
                # 但保留著也不會影響程式運作。
                self.is_connected = True
                self.ip = self.wlan.ifconfig()[0]

            await asyncio.sleep_ms(self.CHECK_INTERVAL_MS)


    async def _connect_from_config(self):
        try:
            with open("config.json") as f:
                config = ujson.load(f)
            ssid = config["wifi"]["ssid"]
            pw = config["wifi"]["password"]
            self.ssid = ssid

            self.log(f"Connecting to {ssid}...")
            self.wlan.connect(ssid, pw)

            # 等待 10 秒
            for _ in range(10):
                if self.wlan.isconnected(): return True
                await asyncio.sleep(1)
        except Exception as e:
            self.log(f"Connect fail: {e}")
        return False

    async def on_loop(self) -> None:
        """前台 UI 渲染循環

        雙色 OLED 佈局：
          - 黃色區 (0-15) : 標題 "Wi-Fi"
          - 藍色區 (16-63): 狀態 (ONLINE/OFFLINE) + IP 或提示文字
        """
        self.log("UI Loop Started")
        dm = DisplayManager(self.manager.display)
        while True:
            if not self.manager.display:
                break
            dm.clear()

            # ── 黃色頂欄：標題置中 ──
            dm.draw_header_centered("Wi-Fi")

            # ── 藍色區：連線狀態 ──
            if self.is_connected:
                # 連線中：顯示 ONLINE + 反白 IP
                dm.draw_text_centered("- ONLINE -", 22)

                # IP 反白顯示，水平置中
                ip_w = len(self.ip) * 8 + 4
                ip_x = max(0, (128 - ip_w) // 2)
                dm.draw_fill_rect(ip_x, 40, ip_w, 11, 1)
                dm.draw_text(self.ip, ip_x + 2, 42, 0)
            else:
                # 離線：顯示 OFFLINE + 動態提示
                dm.draw_text_centered("- OFFLINE -", 22)
                dm.draw_text_centered("Connecting...", 40)

            dm.commit()
            await asyncio.sleep(1)

    def handle_input(self, button_id, is_long_press=False):
        if button_id == 17 and not is_long_press:
            self.log("Manual Reset Triggered")
            self.wlan.disconnect()
