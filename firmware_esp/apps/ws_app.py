import gc
import socket
import time

import machine
import network
import uasyncio as asyncio
import ujson
from async_websocket_client import AsyncWebsocketClient
from base_app import BaseApp
from common import build_server_url, get_server_config
from display_manager import DisplayManager


class WsApp(BaseApp):
    # 隱式狀態機常數
    STATE_IDLE       = 0  # 未連接，等待使用者確認
    STATE_CONNECTING = 1  # 正在嘗試連線
    STATE_CONNECTED  = 2  # 已連線

    # 配置常量
    HEARTBEAT_INTERVAL_S = 20
    SYNC_THRESHOLD_S = 60
    DISCOVERY_PORT = 50000  # 伺服器廣播端口

    # 類別屬性：供選單在未實例化時讀取
    name = "WebSocket"
    icon = bytearray(
        [
            0x00, 0x00, 0x00, 0x00, 0x3C, 0x00, 0x0C, 0x24, 0x30, 0x0C, 0x24, 0x30,
            0x0C, 0x24, 0x30, 0x0C, 0x24, 0x30, 0x0C, 0x24, 0x30, 0x3F, 0xFF, 0xFC,
            0x30, 0x00, 0x0C, 0x30, 0x00, 0x0C, 0x30, 0x00, 0x0C, 0x30, 0x00, 0x0C,
            0x30, 0x00, 0x0C, 0x30, 0x00, 0x0C, 0x3F, 0xFF, 0xFC, 0x00, 0x3C, 0x00,
            0x00, 0x3C, 0x00, 0x00, 0x3C, 0x00, 0x00, 0x3C, 0x00, 0x00, 0x3C, 0x00,
            0x00, 0x3C, 0x00, 0x00, 0x3C, 0x00, 0x00, 0x3C, 0x00, 0x00, 0x00, 0x00,
        ]
    )
    icon_small = bytearray(
        [
            0x24, 0x24, 0x24, 0x24, 0x7E, 0x42, 0x42, 0x42,
            0x42, 0x42, 0x42, 0x7E, 0x18, 0x18, 0x18, 0x18,
            0x18, 0x18, 0x18, 0x18, 0x00, 0x00, 0x00, 0x00,
            0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        ]
    )

    def __init__(self, manager):
        super().__init__(manager)
        self.ws_client = AsyncWebsocketClient(ms_delay_for_read=50)
        self.is_connected = False
        self.server_url = ""
        self.last_sync_time = "Never"
        self._state = self.STATE_IDLE   # 初始化從「等待確認」開始
        self._local_bg_task = None

        # NOTE: WebSocket 訊息路由表
        self._ws_router = {
            "pomo_cmd": "pomodoroapp",
        }

    async def on_start(self):
        """進入前台時調用。

        若為背景常駐，更新狀態反映實際連線情況；
        若為 UI-onlyïappsï保持 IDLE，不自動啟動連線。
        """
        app_id = self.__class__.__name__.lower().replace("_", "")
        if app_id in self.manager._bg_app_ids:
            # 已常駐：狀態依正在追蹤的連線情況
            self._state = self.STATE_CONNECTED if self.is_connected else self.STATE_CONNECTING
        else:
            # UI-only 模式：等待使用者手動觸發
            self._state = self.STATE_IDLE

    async def on_stop(self):
        """退出前台時調用。

        狀態變體權：
          - IDLE       → 不常駐，准備被銷毀
          - CONNECTING → 將自己升級為背景。連線成功則繼續。失敗則需事後手動重進
          - CONNECTED  → 將自己升級為背景，繼續連線
        """
        app_id = self.__class__.__name__.lower().replace("_", "")

        if self._local_bg_task is None:
            # 已常駐模式（0=常駐任務非自己所演），不處理
            return

        if self._state == self.STATE_IDLE:
            # IDLE 退出：取消任務，准備被銷毀
            self.log("Exit from IDLE: will be destroyed.")
            self._local_bg_task.cancel()
            self._local_bg_task = None
        else:
            # CONNECTING 或 CONNECTED 退出：升級為背景常駐
            self.log(f"Exit from state={self._state}: upgrading to background.")
            self.manager._bg_app_ids.add(app_id)
            self._local_bg_task = None  # 放棄所有權，任務繼續运行

    def handle_input(self, button_id: int, is_long_press: bool = False) -> None:
        """Pin 17 短按切換連線狀態。

        IDLE       → 開始連線 (STATE_CONNECTING)
        CONNECTING → 取消連線 (STATE_IDLE)
        CONNECTED  → 斷開連線 (STATE_IDLE)

        Args:
            button_id (int): 按鍵 ID　16=Left, 17=Right
            is_long_press (bool): 是否為長按
        """
        if button_id != 17 or is_long_press:
            return
        
        if self._state == self.STATE_IDLE:
            self.log("User confirmed: starting connection.")
            self._state = self.STATE_CONNECTING
            if self._local_bg_task is None:
                self._local_bg_task = asyncio.create_task(self.on_background_loop())

        elif self._state == self.STATE_CONNECTING:
            self.log("User cancelled: aborting connection.")
            self._state = self.STATE_IDLE
            if self._local_bg_task:
                self._local_bg_task.cancel()
                self._local_bg_task = None

        elif self._state == self.STATE_CONNECTED:
            self.log("User requested disconnect.")
            self._state = self.STATE_IDLE
            self.is_connected = False
            asyncio.create_task(self.ws_client.close())
            if self._local_bg_task:
                self._local_bg_task.cancel()
                self._local_bg_task = None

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
                    gc.collect()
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
        """連線維護循環。

        進入時將狀態設為 CONNECTING，
        升級 TAG 後或 config bg_app 呼叫時也從 CONNECTING 開始。
        循環持續到狀態被設為 IDLE（用戶手動斷線）為止。
        """
        # NOTE: 若 config.json 中尚無有效 key，代表設備尚未配對。
        try:
            with open("config.json") as f:
                _cfg = ujson.load(f)
            if not _cfg.get("info", {}).get("key", ""):
                self.log("No key in config, skipping WS service.")
                self.is_connected = False
                self._state = self.STATE_IDLE
                return
        except Exception as e:
            self.log(f"Config read error, skipping WS: {e}")
            self._state = self.STATE_IDLE
            return

        # 進入時強制為 CONNECTING（從 config 當 bg 或由 handle_input 觸發都是此路徑）
        self._state = self.STATE_CONNECTING
        self.log("Connection loop started.")
        asyncio.create_task(self._message_receiver())

        fail_count = 0
        # 循環持續到用戶手動將狀態設回 IDLE
        while self._state != self.STATE_IDLE:
            # 檢查 Wi-Fi 連線
            wlan = network.WLAN(network.STA_IF)
            if not wlan.isconnected():
                self.is_connected = False
                self._state = self.STATE_CONNECTING
                await asyncio.sleep(1)
                continue

            if not await self.ws_client.open():
                self.is_connected = False
                self._state = self.STATE_CONNECTING
                self.log("WS not connected, attempting handshake...")

                success = await self._connect_ws()
                if not success:
                    fail_count += 1
                    if fail_count >= 3:
                        self.log("Persistent fail, starting discovery...")
                        await self._discover_server(timeout=5)
                        fail_count = 0
                else:
                    fail_count = 0
                    self._state = self.STATE_CONNECTED
                    self.is_connected = True
                    self.log("WS handshake success.")
            else:
                self._state = self.STATE_CONNECTED
                self.is_connected = True
                try:
                    await self.ws_client.send(ujson.dumps({"type": "ping"}))
                except Exception:
                    self.is_connected = False
                    self._state = self.STATE_CONNECTING

            await asyncio.sleep(self.HEARTBEAT_INTERVAL_S)

        self.log("Connection loop exited (IDLE).")
        self.is_connected = False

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
            key = config["info"].get("key", "")
            chip_id = machine.unique_id().hex()

            host, port = get_server_config()

            if not host or not key:
                self.log("Missing host or Key.")
                return False

            # NOTE: 先以非同步 HTTP GET /ping/ 確認伺服器存活，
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
            self.server_url = build_server_url("ws", f"/devices/ws/status/{chip_id}/")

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
        """前台 UI 渲染循環（三態顯示）

        狀態即畫面：
          STATE_IDLE       → 提示使用者按 [R] 開始連線
          STATE_CONNECTING → 顯示正在嘗試中，[R] 可取消
          STATE_CONNECTED  → 顯示已連線，[R] 可斷開

        雙色 OLED 佈局：
          - 黃色區 (0-15) : 標題 "WebSocket"
          - 藍色區 (16-63): 狀態 + 名稱 + 操作提示
        """
        dm = DisplayManager(self.manager.display)
        while True:
            dm.clear()
            dm.draw_header_centered("WebSocket")

            state = self._state

            if state == self.STATE_IDLE:
                # 等待確認畫面
                dm.draw_text_centered("- OFFLINE -", 22)
                dm.draw_text_centered("Press [R] to", 36)
                dm.draw_text_centered("connect", 46)

            elif state == self.STATE_CONNECTING:
                # 連線中畫面
                dm.draw_text_centered("Connecting...", 22)
                dm.draw_text_centered(self.server_url[-10:] if self.server_url else "", 36)
                dm.draw_text_centered("[R] Cancel", 54)

            else:  # STATE_CONNECTED
                # 已連線畫面
                dm.draw_banner("  ONLINE  ", 20)
                dm.draw_text_centered(f"Sync: {self.last_sync_time}", 38)
                dm.draw_text_centered("[R] Disconnect", 54)

            dm.commit()
            await asyncio.sleep(1)
