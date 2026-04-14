import network
import uasyncio as asyncio
import ujson
from libs.base_app import BaseApp


class WifiApp(BaseApp):
    """Wi-Fi 連線管理服務

    負責維護 Wi-Fi 連線狀態，斷線時自動重連。
    其他 App 可透過 manager.get_app("wifiapp") 存取連線資訊。
    """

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

    async def on_background_loop(self):
        """背景維護連線邏輯"""
        self.log("背景任務啟動")
        while True:
            connected = self.wlan.isconnected()

            if not connected:
                if self.is_connected:
                    self.log("Wi-Fi 斷線，嘗試重新連線...")
                self.is_connected = False
                await self._connect_from_config()
            else:
                if not self.is_connected:
                    self.ip = self.wlan.ifconfig()[0]
                    self.log(f"Wi-Fi 已連線, IP: {self.ip}")
                self.is_connected = True
                self.ip = self.wlan.ifconfig()[0]

            await asyncio.sleep_ms(self.CHECK_INTERVAL_MS)

    async def _connect_from_config(self):
        """從 config.json 讀取憑證並連線

        Returns:
            bool: 是否連線成功
        """
        try:
            with open("config.json", "r") as f:
                config = ujson.load(f)
            ssid = config["wifi"]["ssid"]
            pw = config["wifi"]["password"]
            self.ssid = ssid

            self.log(f"正在連線至 {ssid}...")

            # 強制清空軟重啟殘留的「假連線」狀態
            self.wlan.disconnect()
            await asyncio.sleep_ms(500)
            self.wlan.connect(ssid, pw)

            # 等待最多 10 秒
            for _ in range(10):
                if self.wlan.isconnected():
                    return True
                await asyncio.sleep(1)
        except Exception as e:
            self.log(f"連線失敗: {e}")
        return False
