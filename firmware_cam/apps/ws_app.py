import machine
import socket
import time
import uasyncio as asyncio
import ubinascii
import ujson
from libs.async_websocket_client import AsyncWebsocketClient
from libs.base_app import BaseApp


class WsApp(BaseApp):
    """WebSocket 通訊服務

    負責管理 WebSocket 連線、心跳維護、訊息接收與時間同步。
    握手成功後自動將 MJPEG 串流資訊發送給伺服器。
    """

    # 配置常量
    HEARTBEAT_INTERVAL_S = 20
    SYNC_THRESHOLD_S = 60
    DISCOVERY_PORT = 50000

    def __init__(self, manager):
        super().__init__(manager)
        self.name = "WebSocket"
        self.ws_client = AsyncWebsocketClient(ms_delay_for_read=50)
        self.is_connected = False
        self.server_url = ""
        self.last_sync_time = "Never"

    async def _discover_server(self, timeout=10):
        """監聽 UDP 廣播以獲取伺服器 IP 與端口

        Args:
            timeout (int): 監聽超時秒數

        Returns:
            str | None: 發現的伺服器 IP，超時則回傳 None
        """
        self.log(f"透過 UDP 搜尋伺服器 (Port {self.DISCOVERY_PORT})...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setblocking(False)
        try:
            sock.bind(("", self.DISCOVERY_PORT))
            start_t = time.time()
            while time.time() - start_t < timeout:
                try:
                    raw, addr = sock.recvfrom(1024)
                    udp_ip = addr[0]

                    try:
                        payload = ujson.loads(raw)
                    except Exception:
                        payload = {}

                    server_ip = payload.get("url", udp_ip) or udp_ip
                    server_port = payload.get("port", None)

                    self.log(f"收到伺服器廣播: {server_ip}:{server_port or '(no port)'}")

                    # 更新 config.json 永久保存
                    with open("config.json", "r") as f:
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
                        self.log("伺服器配置已更新至 config.json")
                    return server_ip
                except OSError:
                    await asyncio.sleep(1)
        except Exception as e:
            self.log(f"UDP 搜尋錯誤: {e}")
        finally:
            sock.close()
        return None

    async def _sync_time(self, server_dt_list):
        """同步 RTC 時間

        Args:
            server_dt_list (list): 伺服器 datetime 列表
        """
        try:
            s_y, s_m, s_d, s_wd, s_h, s_min, s_s, _ = server_dt_list
            server_ts = time.mktime((s_y, s_m, s_d, s_h, s_min, s_s, s_wd, 0))
            local_ts = time.time()

            diff = abs(server_ts - local_ts)
            if diff > self.SYNC_THRESHOLD_S:
                self.log(f"時間同步中，偏差: {diff}s")
                machine.RTC().datetime(tuple(server_dt_list))
                self.last_sync_time = "{:02d}:{:02d}:{:02d}".format(s_h, s_min, s_s)
        except Exception as e:
            self.log(f"時間同步錯誤: {e}")

    def _clear_key_and_stop(self):
        """清空無效的 key 並重置連線狀態"""
        try:
            with open("config.json", "r") as f:
                config = ujson.load(f)
            config["info"]["key"] = ""
            with open("config.json", "w") as f:
                ujson.dump(config, f)

            self.is_connected = False
            asyncio.create_task(self.ws_client.close())
            self.log("Key 已失效並清除，等待自動註冊流程接手...")
        except Exception as e:
            self.log(f"清除 Key 失敗: {e}")

    async def _message_receiver(self):
        """持續接收並解析伺服器訊息的背景任務"""
        while True:
            if await self.ws_client.open():
                msg = await self.ws_client.recv()
                if msg:
                    try:
                        data = ujson.loads(msg)
                        msg_type = data.get("type")
                        status = data.get("status")
                        code = data.get("code")

                        if msg_type == "error" and code == "AUTH_FAILED":
                            self.log("收到 AUTH_FAILED，執行自動清除邏輯")
                            self._clear_key_and_stop()
                            return

                        if status == "alive" and "datetime" in data:
                            await self._sync_time(data["datetime"])
                        elif msg_type == "pong":
                            self.log("收到 Pong (心跳正常)")
                    except Exception as e:
                        self.log(f"訊息處理失敗: {e}")
            await asyncio.sleep(1)

    async def _send_stream_info(self):
        """WebSocket 握手成功後，將 MJPEG 串流資訊發送給伺服器"""
        mjpeg_app = self.manager.get_app("mjpegapp")
        wifi_app = self.manager.get_app("wifiapp")

        if not mjpeg_app or not wifi_app:
            self.log("無法取得 MjpegApp 或 WifiApp 資訊")
            return

        local_ip = wifi_app.ip
        msg = ujson.dumps({
            "type": "stream_info",
            "ip": local_ip,
            "port": mjpeg_app.stream_port,
            "path": mjpeg_app.stream_path,
        })
        await self.ws_client.send(msg)
        stream_url = f"http://{local_ip}:{mjpeg_app.stream_port}/{mjpeg_app.stream_path}"
        self.log(f"串流資訊已發送: {stream_url}")

    async def on_background_loop(self):
        """背景服務主循環：連線管理 + 心跳"""
        self.log("背景服務啟動")
        asyncio.create_task(self._message_receiver())

        fail_count = 0
        while True:
            # NOTE: 檢查 Key 是否存在，若無則持續等待自動註冊
            try:
                with open("config.json", "r") as f:
                    cfg = ujson.load(f)
                if not cfg.get("info", {}).get("key", ""):
                    self.log("缺少 Key，等待自動註冊流程完成...")
                    self.is_connected = False
                    await asyncio.sleep(10)
                    continue
            except:
                await asyncio.sleep(10)
                continue

            wifi_app = self.manager.get_app("wifiapp")
            if not wifi_app or not wifi_app.is_connected:
                self.is_connected = False
                await asyncio.sleep(5)
                continue

            if not await self.ws_client.open():
                self.is_connected = False
                self.log("WebSocket 未連線，嘗試握手...")

                success = await self._connect_ws()
                if not success:
                    fail_count += 1
                    if fail_count >= 2:
                        self.log("連續失敗，啟動 UDP 搜尋...")
                        await self._discover_server()
                        fail_count = 0
                else:
                    fail_count = 0
                    # 握手成功，發送串流資訊
                    await self._send_stream_info()
            else:
                self.is_connected = True
                try:
                    await self.ws_client.send(ujson.dumps({"type": "ping"}))
                except:
                    self.is_connected = False

            await asyncio.sleep(self.HEARTBEAT_INTERVAL_S)

    async def _connect_ws(self):
        """執行 WebSocket 握手
        採用 Header-based 認證

        Returns:
            bool: 是否連線成功
        """
        try:
            with open("config.json", "r") as f:
                config = ujson.load(f)
            ip = config["server"].get("url")
            port = config["server"].get("port") or None
            key = config["info"].get("key", "")
            chip_id = ubinascii.hexlify(machine.unique_id()).decode()

            if not ip or not key:
                self.log("缺少伺服器 IP 或 Key")
                return False

            auth_headers = [
                (b"X-Device-Key", key.encode()),
            ]

            if port:
                self.server_url = f"ws://{ip}:{port}/devices/ws/status/{chip_id}/"
            else:
                self.server_url = f"ws://{ip}/devices/ws/status/{chip_id}/"

            self.log(f"正在連線至 {self.server_url}")
            self.is_connected = await self.ws_client.handshake(
                self.server_url, headers=auth_headers
            )
            return self.is_connected
        except Exception as e:
            self.log(f"連線錯誤: {e}")
            self.is_connected = False
            return False
