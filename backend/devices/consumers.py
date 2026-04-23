import asyncio
import json
import socket
from typing import Any

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer, AsyncWebsocketConsumer
from django.utils import timezone


class DevicePairingConsumer(AsyncWebsocketConsumer):
    """設備配對 WebSocket 消費者
    
    負責處理來自網頁端的 WebSocket 連線，並在背景啟動 UDP 監聽，
    以接收來自 ESP32 的廣播封包，然後將設備資訊轉發給網頁端。
    """

    # 異步監聽配對設備的 UDP 通訊埠
    LISTEN_PORT: int = 50005
    BUFFER_SIZE: int = 1024

    async def connect(self) -> None:
        """處理 WebSocket 連線建立"""
        await self.accept()
        print("DEBUG: 網頁已連線到配對端點，準備開啟 UDP 監聽...")
        self.udp_listen_task = asyncio.create_task(self.listen_for_udp())

    async def disconnect(self, code: int) -> None:
        """處理 WebSocket 連線關閉"""
        print("DEBUG: 網頁配對端點關閉，停止 UDP 監聽...")
        if hasattr(self, 'udp_listen_task'):
            self.udp_listen_task.cancel()

    async def listen_for_udp(self) -> None:
        """在背景監聽 UDP 廣播封包的異步方法"""
        loop = asyncio.get_running_loop()
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("", self.LISTEN_PORT))
        sock.setblocking(False) 

        try:
            while True:
                data, addr = await loop.sock_recvfrom(sock, self.BUFFER_SIZE)
                message = data.decode("utf-8")
                try:
                    payload = json.loads(message)
                    print(f"抓到設備廣播！IP: {addr[0]}, 內容: {payload}")
                    payload["ip"] = addr[0]
                    await self.send(text_data=json.dumps(payload))
                except json.JSONDecodeError:
                    print("收到的廣播不是合法的 JSON 格式")
        except asyncio.CancelledError:
            sock.close()
            print("DEBUG: UDP 配對監聽已安全關閉")
        except Exception as e:
            print(f"UDP 監聽發生未預期錯誤: {e}")
            sock.close()


class DeviceStatusConsumer(AsyncJsonWebsocketConsumer):
    """設備狀態 WebSocket 消費者 (硬體端連線用)

    負責接收來自 ESP32 的長連線，驗證設備身份，
    並即時更新設備的在線狀態 (is_online)，同步計時資料。
    """

    async def connect(self) -> None:
        """處理設備連線建立"""
        self.chip_id = self.scope["url_route"]["kwargs"].get("chip_id")
        
        # 取得所有 Header 並轉為字典方便查詢 (忽略大小寫)
        headers = {k.decode("utf-8").lower(): v.decode("utf-8") for k, v in self.scope.get("headers", [])}
        self.device_key = headers.get("x-device-key", "")

        print(f"📡 收到連線請求: ID={self.chip_id}, Key={self.device_key[:8]}...")

        # 1. 驗證設備身分 (包含 Key)
        self.device = await self._verify_device(self.chip_id, self.device_key)

        # [DEBUG] 無論驗證是否成功，只要有 ID，就先強制寫入資料庫為 在線
        # 這是為了確保網頁上能先亮起綠燈，排除認證失敗造成的狀態滯後
        await self._update_device_status(is_online=True)

        if not self.device:
            # 救急機制：嘗試僅根據 ID 查找，以便決定要把廣播訊息丟給哪個 User 群組
            print(f"⚠️ 設備金鑰驗證不匹配，切換為 ID 優先模式: {self.chip_id}")
            self.device = await self._get_device_by_id_only(self.chip_id)
            
            if not self.device:
                print(f"❌ 設備連線失敗: 資料庫找不到 ID 為 {self.chip_id} 的裝置")
                await self.close(code=4003)
                return

        # 3. 加入用戶專屬的廣播群組
        self.group_name = f"pomodoro_{self.device.owner.user_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)

        await self.accept()
        print(f"✅ 設備強制連線成功: {self.chip_id} (歸屬: {self.device.owner.user_id})")

        # 發送歡迎訊息包含伺服器時間，幫助設備校時
        await self.send_json({
            "status": "alive",
            "type": "pomo_cmd", # 兼容 ESP32 路由
            "datetime": list(timezone.now().timetuple())[:7] + [0]
        })

    async def disconnect(self, close_code: int) -> None:
        """處理設備斷開連線"""
        if hasattr(self, "chip_id") and self.chip_id:
            await self._update_device_status(is_online=False)
            if hasattr(self, "group_name"):
                await self.channel_layer.group_discard(self.group_name, self.channel_name)
            print(f"🔌 設備長連線已斷開: {self.chip_id}")

    async def receive_json(self, content: dict, **kwargs: Any) -> None:
        """接收來自設備的訊息並廣播給網頁前端"""
        msg_type = content.get("type")

        # 1. 處理心跳 (Ping/Pong)
        if msg_type == "ping":
            await self.send_json({
                "status": "alive",
                "datetime": list(timezone.now().timetuple())[:7] + [0]
            })
            return

        # 2. 廣播所有訊息給同群組的所有人 (包含網頁前端)
        if msg_type:
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "device_message",
                    "data": content
                }
            )

    async def device_message(self, event: dict) -> None:
        """處理來自同群組（網頁或其他服務）的轉發訊息"""
        # 將資料直接發送給硬體設備
        await self.send_json(event["data"])

    # ── 內部資料庫操作 ──────────────────────────────────────────

    @database_sync_to_async
    def _get_device_by_id_only(self, chip_id: str):
        """救急：僅根據 ID 查找設備 (不驗證金鑰)"""
        from devices.models import Device
        try:
            return Device.objects.select_related("owner").get(id=chip_id)
        except Device.DoesNotExist:
            return None

    @database_sync_to_async
    def _verify_device(self, chip_id: str, key: str):
        from devices.models import Device
        try:
            return Device.objects.select_related("owner").get(id=chip_id, key=key, is_active=True)
        except Device.DoesNotExist:
            return None

    @database_sync_to_async
    def _update_device_status(self, is_online: bool) -> None:
        from devices.models import Device
        Device.objects.filter(id=self.chip_id).update(
            is_online=is_online,
            last_seen=timezone.now() if is_online else None
        )