import binascii
import machine
import socket
import uasyncio as asyncio
import ujson
import urequests
from libs.base_app import BaseApp

# NOTE: 後端 UDP 監聽端口（DevicePairingConsumer 使用）
_UDP_BROADCAST_PORT = 50005

# NOTE: 輪詢間隔（秒）
_POLL_INTERVAL_S = 5

class RegisterApp(BaseApp):
    """ESP32-CAM 自動註冊應用程式

    流程：
      1. 背景循環檢查 config.json 中是否含有有效 key。
      2. 若無 key，則啟動自動註冊流程：
         - 發送 UDP 廣播通知後端。
         - 輪詢 HTTP API 檢查是否核發 key。
      3. 取得 key 後寫回 config.json，並通知系統。

    此 App 無 UI，完全在背景自動運行。
    """

    def __init__(self, manager):
        super().__init__(manager)
        self.name = "Register"
        self._is_registering = False

    def _get_config(self):
        try:
            with open("config.json", "r") as f:
                return ujson.load(f)
        except:
            return {}

    def _save_key(self, key):
        try:
            config = self._get_config()
            if "info" not in config: config["info"] = {}
            config["info"]["key"] = key
            with open("config.json", "w") as f:
                ujson.dump(config, f)
            return True
        except Exception as e:
            self.log(f"儲存 Key 失敗: {e}")
            return False

    async def _registration_flow(self):
        """自動化註冊流程"""
        if self._is_registering: return
        self._is_registering = True
        
        self.log("偵測到 Key 缺失，啟動自動註冊流程...")
        
        try:
            config = self._get_config()
            chip_id = binascii.hexlify(machine.unique_id()).decode()
            device_type = config.get("info", {}).get("type", "camera")
            server_ip = config.get("server", {}).get("url", "")
            server_port = config.get("server", {}).get("port", 8080)

            if not server_ip:
                self.log("錯誤: config.json 缺少伺服器 IP，無法註冊")
                self._is_registering = False
                return

            # UDP 廣播內容
            payload = ujson.dumps({"id": chip_id, "type": device_type})
            
            # 建立 UDP Socket
            udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            udp_sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            
            api_url = f"http://{server_ip}:{server_port}/devices/check_key/{chip_id}/"
            
            while True:
                # 1. 發送廣播
                try:
                    udp_sock.sendto(payload.encode(), ("255.255.255.255", _UDP_BROADCAST_PORT))
                    self.log("已發送註冊廣播 (UDP)")
                except:
                    pass

                # 2. 輪詢 API
                try:
                    res = urequests.get(api_url)
                    if res.status_code == 200:
                        data = res.json()
                        if data.get("status") == "success" and data.get("key"):
                            new_key = data["key"]
                            res.close()
                            self.log(f"註冊成功！取得 Key: {new_key[:8]}...")
                            self._save_key(new_key)
                            break
                    res.close()
                except:
                    pass

                await asyncio.sleep(_POLL_INTERVAL_S)
            
            udp_sock.close()
            
        except Exception as e:
            self.log(f"註冊流程發生異常: {e}")
        finally:
            self._is_registering = False
            self.log("註冊流程結束")

    async def on_background_loop(self):
        """背景監控 Key 狀態"""
        while True:
            config = self._get_config()
            key = config.get("info", {}).get("key", "")
            
            if not key:
                # 若無 Key，執行註冊流程
                await self._registration_flow()
            
            # 每分鐘檢查一次，或依需求調整
            await asyncio.sleep(60)
