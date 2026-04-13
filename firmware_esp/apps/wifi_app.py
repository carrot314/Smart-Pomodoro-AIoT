import network
import uasyncio as asyncio
import ujson
from libs.base_app import BaseApp


class WifiApp(BaseApp):
    # 配置常量
    CHECK_INTERVAL_MS = 10000

    def __init__(self, manager):
        super().__init__(manager)
        self.name = "Wi-Fi"
        self.wlan = network.WLAN(network.STA_IF)
        self.wlan.active(True)
        self.ip = "0.0.0.0"
        self.ssid = ""
        self.is_connected = False

        # 基礎圖標 (無線波形)
        self.icon = bytearray(
            [
                0x00, 0x00, 0x07, 0xE0, 0x18, 0x18, 0x20, 0x04,
                0x47, 0xE2, 0x88, 0x11, 0x90, 0x09, 0xA3, 0xC5,
                0xA4, 0x25, 0xA4, 0x25, 0x01, 0x80, 0x01, 0x80,
                0x01, 0x80, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
            ]
        )

    async def on_background_loop(self):
        """背景維護連線邏輯"""
        self.log("BG Task Started")
        while True:
            # 檢查連線狀態
            connected = self.wlan.isconnected()
            
            if not connected:
                if self.is_connected:
                    self.log("Wi-Fi Lost, reconnecting...")
                self.is_connected = False
                await self._connect_from_config()
            else:
                if not self.is_connected:
                    self.log("Wi-Fi Connected.")
                self.is_connected = True
                self.ip = self.wlan.ifconfig()[0]

            await asyncio.sleep_ms(self.CHECK_INTERVAL_MS)

    async def _connect_from_config(self):
        try:
            with open("config.json", "r") as f:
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

    async def on_loop(self):
        self.log("UI Loop Started")
        display = self.manager.display
        while True:
            if not display: break
            display.fill(0)
            display.text("Wi-Fi Status", 10, 15, 1)
            display.hline(10, 25, 100, 1)

            if self.is_connected:
                display.text(f"SSID: {self.ssid}", 10, 30, 1)
                display.text(f"IP: {self.ip}", 10, 40, 1)
                display.text("Status: ONLINE", 10, 50, 1)
            else:
                display.text("Status: OFFLINE", 10, 35, 1)
                display.text("Connecting...", 10, 45, 1)

            display.show()
            await asyncio.sleep(1)

    def handle_input(self, button_id, is_long_press=False):
        if button_id == 4 and not is_long_press:
            self.log("Manual Reset Triggered")
            self.wlan.disconnect()
