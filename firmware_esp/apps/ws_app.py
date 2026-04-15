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

        # NOTE: WebSocket 訊息路由表：{ 訊息 type → 目標 App ID }
        # WsApp 收到訊息後根據 type 查表，將 data 轉發給對應 App 的 handle_ws_event()
        self._ws_router = {
            "pomo_cmd": "pomodoroapp",  # 番茄鐘控制指令（可來自 AI / 網頁遠端 / 排程）
        }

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
        """監聽 UDP 廣播以獲取伺服器 IP 與端口。

        廣播封包格式（JSON）：
          - code (int)   : 狀態碼，0 代表正常廣播
          - port (int)   : 伺服器 HTTP/WS 端口（可選，缺省不更新）
          - url  (str)   : 伺服器 IP/域名（可選，缺省使用 UDP 來源 IP）

        Args:
            timeout (int): 最長等待秒數，預設 10 秒。

        Returns:
            str | None: 找到的伺服器 IP，若超時則回傳 None。
        """
        self.log(f"Searching for server via UDP (Port {self.DISCOVERY_PORT})...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setblocking(False)
        try:
            sock.bind(("", self.DISCOVERY_PORT))
            start_t = time.time()
            while time.time() - start_t < timeout:
                try:
                    raw, addr = sock.recvfrom(1024)
                    udp_ip = addr[0]

                    # 嘗試解析 JSON 廣播封包
                    try:
                        payload = ujson.loads(raw)
                    except Exception:
                        payload = {}

                    # NOTE: 若廣播封包包含 url 欄位則優先使用，否則使用 UDP 來源 IP
                    server_ip = payload.get("url", udp_ip) or udp_ip
                    # NOTE: port 欄位可選；若廣播未提供則保留 config 中現有值（填 None 跳過更新）
                    server_port = payload.get("port", None)

                    self.log(f"Found server: {server_ip}:{server_port or '(no port)'}")

                    # 讀取 config，按需更新 ip 與 port
                    with open("config.json") as f:
                        config = ujson.load(f)

                    changed = False
                    if config["server"].get("url") != server_ip:
                        config["server"]["url"] = server_ip
                        changed = True
                    if server_port is not None and config["server"].get("port") != server_port:
                        config["server"]["port"] = server_port
                        changed = True

                    if changed:
                        with open("config.json", "w") as f:
                            ujson.dump(config, f)
                        self.log("Server config updated in config.json")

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

    async def _check_server_alive(self, host: str, port: int, timeout_s: float = 3.0) -> bool:
        """非同步 HTTP GET /ping/ 探測伺服器是否存活。

        使用 asyncio.open_connection() 建立 TCP 連線後發送最小 HTTP 請求，
        確認 Django/ASGI 伺服器真正在回應，而非僅驗證端口開著。
        全程 non-blocking，不阻塞 asyncio 事件迴圈。

        Args:
            host (str): 目標 IP 或域名。
            port (int): 目標 HTTP 埠號。
            timeout_s (float): 最長等待秒數，預設 3 秒。

        Returns:
            bool: 若伺服器回傳 HTTP 2xx 則為 True，否則為 False。
        """
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(host, port),
                timeout_s,
            )
            # 發送最小 HTTP/1.0 GET 請求（不需 keep-alive）
            request = (
                f"GET /ping/ HTTP/1.0\r\n"
                f"Host: {host}\r\n"
                f"Connection: close\r\n"
                f"\r\n"
            )
            writer.write(request.encode())
            await writer.drain()
            # 只讀狀態行，不需讀完整 body
            status_line = await asyncio.wait_for(reader.readline(), timeout_s)
            writer.close()
            # HTTP/1.x 2xx 表示伺服器存活
            ok = b" 200 " in status_line or b" 204 " in status_line
            if not ok:
                self.log(f"Server ping got: {status_line.decode().strip()}")
            return ok
        except asyncio.TimeoutError:
            self.log(f"Server ping timeout ({timeout_s}s): {host}:{port}")
            return False
        except Exception as e:
            self.log(f"Server ping failed: {e}")
            return False

    async def _message_receiver(self):
        """WebSocket 訊息接收與路由分發迴圈。

        系統級訊息（AUTH_FAILED、心跳回覆）由 WsApp 自行處理；
        業務級訊息透過 _ws_router 路由表查表後，轉發給對應 App 的
        handle_ws_event() 方法。
        """
        while True:
            if await self.ws_client.open():
                msg = await self.ws_client.recv()
                if msg:
                    try:
                        data = ujson.loads(msg)
                        msg_type = data.get("type")

                        # ── 系統級訊息：WsApp 自行處理 ──
                        if msg_type == "error" and data.get("code") == "AUTH_FAILED":
                            self.log("Received AUTH_FAILED. Clearing key.")
                            self._clear_key_and_stop()
                            return

                        if data.get("status") == "alive" and "datetime" in data:
                            await self._sync_time(data["datetime"])
                            await asyncio.sleep(1)
                            continue

                        # ── 業務級訊息：查路由表，分發給對應 App ──
                        if msg_type and msg_type in self._ws_router:
                            target_id = self._ws_router[msg_type]
                            target_app = self.manager.get_app(target_id)
                            if target_app:
                                target_app.handle_ws_event(data)
                            else:
                                self.log(f"Router target not found: {target_id}")
                        elif msg_type:
                            self.log(f"Unrouted WS type: {msg_type}")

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
                # FIX: 原為 sleep(5)，導致 WiFi 已連後 WS 還要再等最多 5s 才側測到。
                # 改為 sleep(1) 大幅縮短等待樣本間隔。
                await asyncio.sleep(1)
                continue

            if not await self.ws_client.open():
                self.is_connected = False
                self.log("WS not connected, attempting handshake...")

                success = await self._connect_ws()
                if not success:
                    fail_count += 1
                    # FIX: 原為 >= 2 即觸發 UDP 搜尋（最多阴10s）。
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

    def send_upstream(self, payload: dict) -> None:
        """供其他 App 呼叫，透過 WS 向後端發送上行訊息。

        採用 fire-and-forget 模式（asyncio.create_task），
        呼叫方無需 await，即使 WS 當前未連線也不會阻塞。
        若未連線則靜默忽略。

        Args:
            payload (dict): 要發送的 JSON 訊息內容。
        """
        if not self.is_connected:
            self.log("send_upstream: WS not connected, dropping message.")
            return
        asyncio.create_task(self._do_send(payload))

    async def _do_send(self, payload: dict) -> None:
        """實際執行發送的非同步輔助方法。

        Args:
            payload (dict): 要發送的 JSON 訊息內容。
        """
        try:
            await self.ws_client.send(ujson.dumps(payload))
        except Exception as e:
            self.log(f"send_upstream error: {e}")
            self.is_connected = False

    async def _connect_ws(self):
        try:
            with open("config.json") as f:
                config = ujson.load(f)
            host = config["server"].get("url")
            # NOTE: port 為可選欄位。若未設定（None / 0 / ""），視為使用協議預設端口，
            # URL 中不附加 :{port}，例如直接使用 api.arrotpea.icu 作為根路徑。
            port = config["server"].get("port") or None
            key = config["info"].get("key", "")
            chip_id = machine.unique_id().hex()

            if not host or not key:
                self.log("Missing host or Key.")
                return False

            # NOTE: 先以非同步 HTTP GET /ping/ 確認伺服器存活，
            # 此方式不僅驗證端口可達，也確認 Django/ASGI 真的在回應。
            probe_port = port if port else 80
            self.log(f"Server ping: {host}:{probe_port}/ping/")
            alive = await self._check_server_alive(host, probe_port, timeout_s=3.0)
            if not alive:
                self.log("Server not reachable, skipping WS handshake.")
                return False

            # NOTE: Key 改透過 HTTP Header 傳送，不再暴露於 URL 中，提升安全性
            auth_headers = [
                (b"X-Device-Key", key.encode()),
            ]

            # 根據 port 是否存在動態拼接 URL
            if port:
                self.server_url = f"ws://{host}:{port}/devices/ws/status/{chip_id}/"
            else:
                self.server_url = f"ws://{host}/devices/ws/status/{chip_id}/"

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
