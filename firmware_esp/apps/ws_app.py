import machine
import time
import socket
import uasyncio as asyncio
import ujson
from libs.async_websocket_client import AsyncWebsocketClient
from libs.base_app import BaseApp


class WsApp(BaseApp):
    # 配置常量
    HEARTBEAT_INTERVAL_S = 20
    SYNC_THRESHOLD_S = 60
    DISCOVERY_PORT = 50000  # 伺服器廣播端口

    def __init__(self, manager):
        super().__init__(manager)
        self.name = "WebSocket"
        self.ws_client = AsyncWebsocketClient(ms_delay_for_read=50)
        self.is_connected = False
        self.server_url = ""
        self.last_sync_time = "Never"

        # 圖標 (插頭/連接)
        self.icon = bytearray(
            [
                0x00, 0x00, 0x01, 0x80, 0x01, 0x80, 0x03, 0xC0,
                0x03, 0xC0, 0x07, 0xE0, 0x07, 0xE0, 0x1F, 0xF8,
                0x1F, 0xF8, 0x0F, 0xF0, 0x0F, 0xF0, 0x07, 0xE0,
                0x03, 0xC0, 0x01, 0x80, 0x00, 0x00, 0x00, 0x00,
            ]
        )

    async def _discover_server(self, timeout=10):
        """監聽 UDP 廣播以獲取伺服器 IP"""
        self.log(f"Searching for server via UDP (Port {self.DISCOVERY_PORT})...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setblocking(False)
        try:
            # 綁定所有介面
            sock.bind(("", self.DISCOVERY_PORT))
            start_t = time.time()
            while time.time() - start_t < timeout:
                try:
                    data, addr = sock.recvfrom(1024)
                    server_ip = addr[0]
                    self.log(f"Found server broadcast from: {server_ip}")
                    
                    # 更新 config.json 永久保存
                    with open("config.json", "r") as f:
                        config = ujson.load(f)
                    if config["server"]["url"] != server_ip:
                        config["server"]["url"] = server_ip
                        with open("config.json", "w") as f:
                            ujson.dump(config, f)
                        self.log("Server IP updated in config.json")
                    return server_ip
                except OSError:
                    # 沒有資料，繼續等待
                    await asyncio.sleep(1)
        except Exception as e:
            self.log(f"Discovery error: {e}")
        finally:
            sock.close()
        return None

    async def _sync_time(self, server_dt_list):
        try:
            s_y, s_m, s_d, s_wd, s_h, s_min, s_s, _ = server_dt_list
            server_ts = time.mktime((s_y, s_m, s_d, s_h, s_min, s_s, s_wd, 0))
            local_ts = time.time()
            
            diff = abs(server_ts - local_ts)
            is_foreground = (self.manager.current_app == self)
            
            if diff > self.SYNC_THRESHOLD_S or is_foreground:
                self.log(f"Syncing time. Diff: {diff}s")
                machine.RTC().datetime(tuple(server_dt_list))
                self.last_sync_time = "{:02d}:{:02d}:{:02d}".format(s_h, s_min, s_s)
        except Exception as e:
            self.log(f"Time sync error: {e}")

    async def _message_receiver(self):
        while True:
            if await self.ws_client.open():
                msg = await self.ws_client.recv()
                if msg:
                    try:
                        data = ujson.loads(msg)
                        if data.get("status") == "alive" and "datetime" in data:
                            await self._sync_time(data["datetime"])
                    except Exception as e:
                        self.log(f"Msg error: {e}")
            await asyncio.sleep(1)

    async def on_background_loop(self):
        self.log("Background service started.")
        asyncio.create_task(self._message_receiver())
        
        fail_count = 0
        while True:
            wifi_app = self.manager.get_app("wifiapp")
            if not wifi_app or not wifi_app.is_connected:
                self.is_connected = False
                await asyncio.sleep(5)
                continue

            if not await self.ws_client.open():
                self.is_connected = False
                self.log("WS not connected, attempting handshake...")
                
                success = await self._connect_ws()
                if not success:
                    fail_count += 1
                    # 如果連續失敗兩次，嘗試 UDP 搜尋
                    if fail_count >= 2:
                        self.log("Connection persistent fail, starting discovery...")
                        await self._discover_server()
                        fail_count = 0
                else:
                    fail_count = 0
            else:
                self.is_connected = True
                try:
                    await self.ws_client.send(ujson.dumps({"type": "ping"}))
                except:
                    self.is_connected = False

            await asyncio.sleep(self.HEARTBEAT_INTERVAL_S)

    async def _connect_ws(self):
        try:
            with open("config.json", "r") as f:
                config = ujson.load(f)
            ip = config["server"].get("url")
            port = config["server"].get("port", 8080)
            key = config["info"].get("key", "")
            chip_id = machine.unique_id().hex()

            if not ip or not key: 
                self.log("Missing IP or Key.")
                return False

            self.server_url = f"ws://{ip}:{port}/devices/ws/status/{chip_id}/"
            url = f"{self.server_url}?key={key}"
            self.log(f"Connecting to {self.server_url}")
            self.is_connected = await self.ws_client.handshake(url)
            return self.is_connected
        except Exception as e:
            self.log(f"Connect error: {e}")
            self.is_connected = False
            return False

    async def on_loop(self):
        display = self.manager.display
        while True:
            display.fill(0)
            display.text("WS Service", 10, 15, 1)
            display.hline(10, 25, 100, 1)
            
            status = "ONLINE" if self.is_connected else "OFFLINE"
            display.text("Status: " + status, 10, 30, 1)
            display.text("Sync: " + self.last_sync_time, 10, 45, 1)
            
            display.show()
            await asyncio.sleep(1)
