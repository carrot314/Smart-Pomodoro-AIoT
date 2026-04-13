import socket
import time

import machine
import uasyncio as asyncio
import ujson
from async_websocket_client import AsyncWebsocketClient
from base_app import BaseApp
from display_manager import DisplayManager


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
                    with open("config.json") as f:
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
                self.last_sync_time = f"{s_h:02d}:{s_min:02d}:{s_s:02d}"
        except Exception as e:
            self.log(f"Time sync error: {e}")

    def _clear_key_and_stop(self):
        """清空無效的 key 並提醒使用者需要重新註冊"""
        try:
            with open("config.json") as f:
                config = ujson.load(f)
            config["info"]["key"] = ""
            with open("config.json", "w") as f:
                ujson.dump(config, f)
            
            self.is_connected = False
            asyncio.create_task(self.ws_client.close())
            self.log("Key cleared. Please use Register App to re-provision.")
        except Exception as e:
            self.log(f"Failed to clear key: {e}")

    async def _message_receiver(self):
        while True:
            if await self.ws_client.open():
                msg = await self.ws_client.recv()
                if msg:
                    try:
                        data = ujson.loads(msg)
                        
                        if data.get("type") == "error" and data.get("code") == "AUTH_FAILED":
                            self.log("Received AUTH_FAILED. Clearing key and stopping WS.")
                            self._clear_key_and_stop()
                            return
                            
                        if data.get("status") == "alive" and "datetime" in data:
                            await self._sync_time(data["datetime"])
                    except Exception as e:
                        self.log(f"Msg error: {e}")
            await asyncio.sleep(1)

    async def on_background_loop(self) -> None:
        # NOTE: 若 config.json 中尚無有效 key，代表設備尚未配對，
        # 直接退出不進行連線。請先使用 ProvisionApp 完成設備配對。
        try:
            with open("config.json") as f:
                _cfg = ujson.load(f)
            if not _cfg.get("info", {}).get("key", ""):
                self.log("No key in config, skipping WS background service.")
                self.is_connected = False
                return
        except Exception as e:
            self.log(f"Config read error, skipping WS: {e}")
            return

        self.log("Background service started.")
        asyncio.create_task(self._message_receiver())

        fail_count = 0
        while True:
            wifi_app = self.manager.get_app("wifiapp")
            if not wifi_app or not wifi_app.is_connected:
                self.is_connected = False
                # BUG FIX: 原為 sleep(5)，導致 WiFi 已連後 WS 還要再等最多 5s 才側測到。
                # 改為 sleep(1) 大幅縮短等待樣本間隔。
                await asyncio.sleep(1)
                continue

            if not await self.ws_client.open():
                self.is_connected = False
                self.log("WS not connected, attempting handshake...")

                success = await self._connect_ws()
                if not success:
                    fail_count += 1
                    # BUG FIX: 原為 >= 2 即觸發 UDP 搜尋（最多阴10s）。
                    # 改為 >= 3 避免過早進入耗時广播等待。
                    if fail_count >= 3:
                        self.log("Connection persistent fail, starting discovery...")
                        await self._discover_server(timeout=5)  # 縮短 discovery 最長等待
                        fail_count = 0
                else:
                    fail_count = 0
                    self.log("WS handshake success.")
            else:
                self.is_connected = True
                try:
                    await self.ws_client.send(ujson.dumps({"type": "ping"}))
                except:
                    self.is_connected = False

            await asyncio.sleep(self.HEARTBEAT_INTERVAL_S)

    async def _connect_ws(self):
        try:
            with open("config.json") as f:
                config = ujson.load(f)
            ip = config["server"].get("url")
            port = config["server"].get("port", 8080)
            key = config["info"].get("key", "")
            chip_id = machine.unique_id().hex()

            if not ip or not key:
                self.log("Missing IP or Key.")
                return False

            # NOTE: Key 改透過 HTTP Header 傳送，不再暴露於 URL 中，提升安全性
            auth_headers = [
                (b"X-Device-Key", key.encode()),
            ]

            self.server_url = f"ws://{ip}:{port}/devices/ws/status/{chip_id}/"
            self.log(f"Connecting to {self.server_url}")
            self.is_connected = await self.ws_client.handshake(
                self.server_url, headers=auth_headers
            )
            return self.is_connected
        except Exception as e:
            self.log(f"Connect error: {e}")
            self.is_connected = False
            return False

    async def on_loop(self) -> None:
        """前台 UI 渲染循環

        雙色 OLED 佈局：
          - 黃色區 (0-15) : 標題 "WebSocket"
          - 藍色區 (16-63): 連線狀態 + 最後同步時間
        """
        dm = DisplayManager(self.manager.display)
        while True:
            dm.clear()

            # ── 黃色頂欄：標題置中 ──
            dm.draw_header_centered("WebSocket")

            # ── 藍色區：連線狀態 ──
            if self.is_connected:
                # 連線中：反白標籤 ONLINE
                dm.draw_banner("  ONLINE  ", 22)
                dm.draw_text_centered(f"Sync: {self.last_sync_time}", 42)
            else:
                dm.draw_text_centered("OFFLINE", 22)
                dm.draw_text_centered("Waiting...", 40)

            dm.commit()
            await asyncio.sleep(1)
