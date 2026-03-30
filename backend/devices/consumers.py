# devices/consumers.py
import asyncio
import json
import socket

from channels.generic.websocket import (
    AsyncJsonWebsocketConsumer,
    AsyncWebsocketConsumer,
)
from django.utils import timezone
from pomodoros.services import (
    acreate_pomodoro_from_device,
    aupdate_pomodoro_from_device,
)

from .models import Device


class DevicePairingConsumer(AsyncWebsocketConsumer):
    """設備配對 WebSocket 消費者

    負責處理來自網頁端的 WebSocket 連線，並在背景啟動 UDP 監聽，
    以接收來自 ESP32 的廣播封包，然後將設備資訊轉發給網頁端。
    """

    # TODO: 異步監聽配對設備的 UDP 通訊埠，將來需將此規範化為配置文件
    LISTEN_PORT: int = 50005

    BUFFER_SIZE: int = 1024

    async def connect(self) -> None:
        """處理 WebSocket 連線建立

        接受連線，並在背景啟動 UDP 監聽任務，以尋找附近進行配對的設備。
        """
        await self.accept()
        print("DEBUG: 網頁已連線，準備開啟 UDP 監聽...")

        # 🔥 核心魔法：啟動一個背景任務去聽 UDP，綁定在這個 WebSocket 上
        self.udp_listen_task = asyncio.create_task(self.listen_for_udp())

    async def disconnect(self, code: int) -> None:
        """處理 WebSocket 連線關閉

        當網頁端關閉連線時，安全的取消 UDP 監聽任務，並釋放資源。

        Args:
            code (int): 關閉代碼。
        """
        print("DEBUG: 網頁關閉，停止 UDP 監聽...")

        # 網頁一關，立刻「砍掉」這個 UDP 監聽任務，釋放 50005 端口
        if hasattr(self, "udp_listen_task"):
            self.udp_listen_task.cancel()

    async def listen_for_udp(self) -> None:
        """在背景監聽 UDP 廣播封包的異步方法

        設定非阻塞 Socket 等待 ESP32 或者週邊設備的廣播，
        接收到正確的 JSON 後會轉發至前端網頁 WebSocket。

        Raises:
            Exception: 如果 UDP 監聽過程中遭遇不可預期的錯誤。
        """
        # 取得 Django Channels 當前的事件循環
        loop = asyncio.get_running_loop()

        # 建立 UDP Socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # 允許地址重用，避免端口卡死
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("", self.LISTEN_PORT))

        # 🔥 這是最關鍵的一行：讓 Socket 變成非阻塞！
        # 這樣它就不會卡死 Django 的其他進程了
        sock.setblocking(False)

        try:
            while True:
                # 使用異步方式等待封包 (需要 Python 3.11+ 支援，樹莓派新系統都有)
                data, addr = await loop.sock_recvfrom(sock, self.BUFFER_SIZE)

                message = data.decode("utf-8")
                try:
                    payload = json.loads(message)
                    print(f"抓到設備！IP: {addr[0]}, 內容: {payload}")
                    payload["ip"] = addr[0]
                    # 既然都在同一個類別裡，直接丟給前端網頁
                    await self.send(text_data=json.dumps(payload))

                except json.JSONDecodeError:
                    print("收到的廣播不是合法的 JSON 格式")

        except asyncio.CancelledError:
            # 當 self.udp_listen_task.cancel() 被呼叫時，會觸發這裡
            sock.close()
            print("DEBUG: UDP Socket 已安全關閉並釋放")
        except Exception as e:
            print(f"UDP 監聽發生未預期錯誤: {e}")
            sock.close()


class DeviceStatusConsumer(AsyncJsonWebsocketConsumer):
    """設備狀態 WebSocket 消費者

    負責處理來自 ESP32 裝置的 WebSocket 連線，
    支援心跳、番茄鐘建立與更新等訊息類型。
    """

    @staticmethod
    def _format_datetime_for_device() -> list[int]:
        """將當前時間格式化為 MicroPython 裝置可接受的列表格式。

        Returns:
            list[int]: 時間列表 [year, month, day, weekday, hour, minute, second, 0]。
        """
        local_now = timezone.localtime()
        return [
            local_now.year,
            local_now.month,
            local_now.day,
            local_now.isoweekday() % 7,
            local_now.hour,
            local_now.minute,
            local_now.second,
            0,
        ]

    async def connect(self) -> None:
        """處理 WebSocket 連線建立

        驗證路由參數與設備存在性，接受連線後回傳時間同步訊息。
        """
        # 1. 安全檢查
        if (
            "url_route" not in self.scope
            or "device_id" not in self.scope["url_route"]["kwargs"]
        ):
            await self.close()
            return

        # 2. 獲取設備 ID
        self.device_id: str = self.scope["url_route"]["kwargs"]["device_id"]

        # 3. 驗證設備存在性並快取
        try:
            self.device = await Device.objects.select_related("owner").aget(
                id=self.device_id
            )
        except Device.DoesNotExist:
            await self.close()
            return

        # 4. 設定群組名稱並加入群組
        self.room_group_name = f"status_{self.device_id}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)

        # 5. 更新資料庫狀態
        await Device.objects.filter(id=self.device_id).aupdate(
            is_online=True, last_seen=timezone.now()
        )

        # 6. 接受連線並發送時間同步訊息
        await self.accept()
        await self.send_json(
            {
                "status": "alive",
                "datetime": self._format_datetime_for_device(),
            }
        )
        print(f"DEBUG: 設備狀態監聽已連線，設備 ID: {self.device_id}")

    async def disconnect(self, code: int) -> None:
        """處理 WebSocket 連線關閉

        離開群組並更新設備離線狀態。

        Args:
            code (int): 關閉代碼。
        """
        # 1. 斷線時離開群組
        if hasattr(self, "room_group_name"):
            await self.channel_layer.group_discard(
                self.room_group_name, self.channel_name
            )

        # 2. 安全更新資料庫狀態
        if hasattr(self, "device"):
            await Device.objects.filter(id=self.device_id).aupdate(is_online=False)
            print(f"DEBUG: 設備 {self.device_id} 狀態監聽已斷線")

    async def receive_json(self, content: dict, **kwargs) -> None:  # type: ignore[override]
        """接收並處理來自 ESP32 的 JSON 訊息。

        支援以下訊息類型：
        - ``ping``: 心跳包，更新 last_seen 並回傳 pong。
        - ``pomodoro_started``: 建立番茄鐘紀錄並回傳 ID。
        - ``pomodoro_updated``: 更新番茄鐘紀錄狀態。

        Args:
            content (dict): 解碼後的 JSON 訊息內容。
            **kwargs: 額外關鍵字參數。
        """
        message_type = content.get("type")

        if message_type == "ping":
            # 收到心跳包，更新最後上線時間
            await Device.objects.filter(id=self.device_id).aupdate(
                last_seen=timezone.now()
            )
            await self.send_json(
                {
                    "type": "pong",
                    "status": "alive",
                    "datetime": self._format_datetime_for_device(),
                }
            )
            print(f"DEBUG: 收到設備 {self.device_id} 的心跳包")

        # 情境 A：ESP32 按下開始鍵
        elif message_type == "pomodoro_started":
            pomodoro_data = content.get("data", {})

            is_success, result = await acreate_pomodoro_from_device(
                data=pomodoro_data,
                user_instance=self.device.owner,
                device_instance=self.device,
            )

            if is_success:
                await self.send_json(
                    {"type": "pomodoro_started_ack", "pomodoro_id": result["id"]}
                )
            else:
                await self.send_json(
                    {
                        "type": "error",
                        "message": "番茄鐘建立失敗",
                        "errors": result,
                    }
                )

        # 情境 B：ESP32 狀態切換 (例如：25分鐘到，進入5分鐘休息)
        elif message_type == "pomodoro_updated":
            pomodoro_id = content.get("pomodoro_id")
            update_data = content.get("data", {})

            if not pomodoro_id:
                await self.send_json({"type": "error", "message": "缺少 pomodoro_id"})
                return

            is_success, result = await aupdate_pomodoro_from_device(
                pomodoro_id=pomodoro_id,
                data=update_data,
                user_instance=self.device.owner,
            )

            if is_success:
                await self.send_json(
                    {"type": "pomodoro_updated_ack", "status": "success"}
                )
            else:
                await self.send_json(
                    {
                        "type": "error",
                        "message": "番茄鐘更新失敗",
                        "errors": result,
                    }
                )
        else:
            print(f"DEBUG: 收到未知的類型 {message_type}")
