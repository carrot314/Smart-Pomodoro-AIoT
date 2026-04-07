# devices/consumers.py
import asyncio
import json
import socket
from pathlib import Path

from channels.generic.websocket import (
    AsyncJsonWebsocketConsumer,
    AsyncWebsocketConsumer,
)
from django.conf import settings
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

    內建心跳看門狗 (Heartbeat Watchdog) 機制：
    背景任務定期檢查設備的 last_seen 時間，若超過 HEARTBEAT_TIMEOUT_SECONDS
    未收到心跳包，將主動關閉 WebSocket 連線，確保資料庫在線狀態正確更新。
    此機制可有效處理設備異常斷線（如突然斷電）的情況。
    """

    # NOTE: 心跳超時閾值（秒）。設備應在此時間內至少發送一次心跳包 (type: ping)，
    # 否則伺服器將判定設備已離線並主動關閉連線。
    HEARTBEAT_TIMEOUT_SECONDS: int = 90

    # NOTE: 看門狗巡檢間隔（秒）。背景任務每隔此時間檢查一次設備的 last_seen。
    WATCHDOG_CHECK_INTERVAL: int = 30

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

        驗證路由參數與設備存在性，接受連線後回傳時間同步訊息，
        並啟動心跳看門狗背景任務來監控設備是否仍然存活。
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

        # 5. 記錄本次連線的時間戳，用於 disconnect 時的 Race Condition 防護
        self._connected_at = timezone.now()

        # 6. 更新資料庫狀態
        await Device.objects.filter(id=self.device_id).aupdate(
            is_online=True, last_seen=self._connected_at
        )

        # 7. 接受連線並發送時間同步訊息
        await self.accept()
        await self.send_json(
            {
                "status": "alive",
                "datetime": self._format_datetime_for_device(),
            }
        )

        # 8. 啟動心跳看門狗背景任務
        self._watchdog_task = asyncio.create_task(self._heartbeat_watchdog())

        print(f"DEBUG: 設備狀態監聽已連線，設備 ID: {self.device_id}")

    async def disconnect(self, code: int) -> None:
        """處理 WebSocket 連線關閉

        離開群組並安全更新設備離線狀態。
        透過比較 last_seen 時間戳來防止 Race Condition：
        只有當資料庫中的 last_seen 未被更新（即沒有新連線建立）時，
        才會將 is_online 設為 False。

        Args:
            code (int): 關閉代碼。
        """
        # 1. 取消心跳看門狗背景任務
        if hasattr(self, "_watchdog_task"):
            self._watchdog_task.cancel()
            try:
                await self._watchdog_task
            except asyncio.CancelledError:
                pass

        # 2. 斷線時離開群組
        if hasattr(self, "room_group_name"):
            await self.channel_layer.group_discard(
                self.room_group_name, self.channel_name
            )

        # 3. 安全更新資料庫狀態（含 Race Condition 防護）
        # 只有當資料庫中的 last_seen <= 本連線建立時間 (或最後心跳時間) 時，
        # 才判定沒有新連線存在，安全地將設備設為離線。
        if hasattr(self, "device") and hasattr(self, "_connected_at"):
            updated_count = await Device.objects.filter(
                id=self.device_id,
                last_seen__lte=self._connected_at,
            ).aupdate(is_online=False)

            if updated_count > 0:
                print(f"DEBUG: 設備 {self.device_id} 狀態已更新為離線")
            else:
                print(
                    f"DEBUG: 設備 {self.device_id} 已有新連線，跳過離線更新"
                )

    async def _heartbeat_watchdog(self) -> None:
        """心跳看門狗背景任務。

        定期檢查資料庫中設備的 last_seen 時間戳，若超過 HEARTBEAT_TIMEOUT_SECONDS
        未收到心跳包，則判定設備已異常斷線（如斷電），主動關閉 WebSocket 連線，
        從而觸發正常的 disconnect 流程以更新資料庫狀態。

        Raises:
            asyncio.CancelledError: 當連線正常關閉時，此任務會被取消。
        """
        try:
            while True:
                await asyncio.sleep(self.WATCHDOG_CHECK_INTERVAL)

                # 從資料庫重新讀取 last_seen，確保取得最新值
                try:
                    device = await Device.objects.only("last_seen").aget(
                        id=self.device_id
                    )
                except Device.DoesNotExist:
                    print(f"DEBUG: 設備 {self.device_id} 已從資料庫中刪除，關閉連線")
                    await self.close()
                    return

                elapsed = (timezone.now() - device.last_seen).total_seconds()

                if elapsed > self.HEARTBEAT_TIMEOUT_SECONDS:
                    print(
                        f"DEBUG: 設備 {self.device_id} 心跳超時 "
                        f"({elapsed:.0f}s > {self.HEARTBEAT_TIMEOUT_SECONDS}s)，"
                        f"主動關閉連線"
                    )
                    await self.close()
                    return

        except asyncio.CancelledError:
            # 正常取消（連線關閉時觸發），靜默退出
            raise

    async def receive(self, text_data=None, bytes_data=None, **kwargs):
        """
        覆寫底層的 receive 方法來進行流量分流。
        - JSON 字串 (text_data) -> 交給 receive_json 處理
        - 影像二進制 (bytes_data) -> 交給 _save_jpeg_frame 處理
        """
        if bytes_data:
            # 收到二進制流，代表是 ESP32 傳來的 JPEG 影像
            await self._save_jpeg_frame(bytes_data)
        elif text_data:
            # 收到文字，呼叫父類別方法，讓它自動轉成 dict 並觸發 self.receive_json
            await super().receive(text_data=text_data, **kwargs)

    async def _save_jpeg_frame(self, bytes_data: bytes) -> None:
        """
        將接收到的 JPEG 二進制資料非同步存入 MEDIA_ROOT/temp 中。
        檔案名稱以 device_id 命名，例如: media/temp/a0b7652c9738.jpg
        """
        # 1. 取得目錄路徑 (確保 temp 資料夾存在)
        temp_dir = Path(settings.MEDIA_ROOT) / "temp"
        
        # 2. 設定目標檔案路徑
        file_path = temp_dir / f"{timezone.now().strftime('%H%M%S%f')}_{self.device_id}.jpg"

        # 3. 使用 asyncio.to_thread 避免檔案 I/O 阻塞 Django Channels 的異步事件迴圈
        await asyncio.to_thread(self._write_file_sync, temp_dir, file_path, bytes_data)
        
        # (選用) 可以在這裡透過 group_send 廣播給前端網頁，通知他們圖片已更新
        # await self.channel_layer.group_send(
        #     self.room_group_name,
        #     {
        #         "type": "stream_frame_updated",
        #         "url": f"{settings.MEDIA_URL}temp/{self.device_id}.jpg"
        #     }
        # )

    def _write_file_sync(self, temp_dir: Path, file_path: Path, bytes_data: bytes) -> None:
        """實際執行硬碟寫入的同步函數"""
        # 確保資料夾存在 (exist_ok=True 避免重複建立報錯)
        temp_dir.mkdir(parents=True, exist_ok=True)
        
        # 覆寫模式 (wb) 儲存最新的一張畫面
        with open(file_path, "wb") as f:
            f.write(bytes_data)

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
            now = timezone.now()
            self._connected_at = now  # 同步更新本地時間戳，用於 disconnect 的 Race Condition 防護
            await Device.objects.filter(id=self.device_id).aupdate(
                last_seen=now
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
            print(f"DEBUG: 收到未知的類型 {message_type}: {json.dumps(content)}")
