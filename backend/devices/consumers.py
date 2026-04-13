# devices/consumers.py
import asyncio
import json
import socket
from typing import Any

from channels.generic.websocket import (
    AsyncJsonWebsocketConsumer,
    AsyncWebsocketConsumer,
)
from django.utils import timezone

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

    負責處理來自 ESP32 裝置的 WebSocket 連線，僅維護心跳機制。
    番茄鐘管理與 AI 分析結果的業務邏輯已移交至 pomodoros 模組處理。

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

    @staticmethod
    def _extract_header(scope: Any, header_name: str) -> str | None:
        """從 ASGI scope 的 headers 中安全地提取指定 HTTP Header 的值。

        Django Channels 將所有 Header 名稱統一轉換為小寫 bytes，
        故 'X-Device-Key' 應以 b'x-device-key' 形式查找。

        Args:
            scope (dict): Django Channels 的 scope 字典。
            header_name (str): 要提取的 Header 名稱（不區分大小寫）。

        Returns:
            str | None: Header 的字串值，若不存在則回傳 None。
        """
        headers = dict(scope.get("headers", []))
        key_bytes = header_name.lower().encode("utf-8")
        value_bytes = headers.get(key_bytes)
        return value_bytes.decode("utf-8") if value_bytes else None

    async def connect(self) -> None:
        """處理 WebSocket 連線建立

        驗證 URL 路由中的 Device ID 與 HTTP Header 中的 X-Device-Key，
        接受連線後回傳時間同步訊息，並啟動心跳看門狗背景任務來監控設備是否仍然存活。
        """
        # 1. 安全檢查
        if "url_route" not in self.scope or "device_id" not in self.scope["url_route"]["kwargs"]:
            await self.close()
            return

        # 2. 獲取設備 ID
        self.device_id: str = self.scope["url_route"]["kwargs"]["device_id"]

        # 3. 從 HTTP Header 提取 X-Device-Key（Key 不應出現在 URL 中）
        device_key = self._extract_header(self.scope, "X-Device-Key")
        if not device_key:
            print(f"DEBUG: 設備 {self.device_id} 拒絕連線：缺少 X-Device-Key Header。")
            await self.close()
            return

        # 4. 嚴格驗證 Device ID 與 Key 是否匹配，且裝置必須為啟用狀態
        try:
            self.device = await Device.objects.select_related("owner").aget(
                id=self.device_id,
                key=device_key,
                is_active=True,
            )
        except Device.DoesNotExist:
            print(f"DEBUG: 設備 {self.device_id} 驗證失敗：無效的 ID 或 Key，或設備未啟用。")
            # NOTE: 先 accept 再回傳明確的錯誤 JSON，幫助硬體端區分一般網路錯誤與授權失敗
            await self.accept()
            await self.send_json(
                {
                    "type": "error",
                    "code": "AUTH_FAILED",
                    "message": "Invalid Device ID, Key, or device is disabled.",
                }
            )
            await asyncio.sleep(0.5)
            await self.close(code=4001)
            return

        # 5. 設定群組名稱並加入群組
        self.room_group_name = f"status_{self.device_id}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)

        # 6. 記錄本次連線的時間戳，用於 disconnect 時的 Race Condition 防護
        self._connected_at = timezone.now()

        # 7. 更新資料庫狀態
        await Device.objects.filter(id=self.device_id).aupdate(
            is_online=True, last_seen=self._connected_at
        )

        # 8. 接受連線並發送時間同步訊息
        await self.accept()
        await self.send_json(
            {
                "status": "alive",
                "datetime": self._format_datetime_for_device(),
            }
        )

        # 9. 啟動心跳看門狗背景任務
        # 背景任務會定期檢查 last_seen，若設備不正常斷電沒有發送 Ping，此任務將主動關閉連線。
        self._watchdog_task = asyncio.create_task(self._heartbeat_watchdog())

        # NOTE: 預留 AI 分析結果推播頻道（供未來 Device 端硬體反饋功能使用）。
        # 若需接收 AI 結果並直接推播至 ESP32（如蜂鳴器），可在此加入對應的群組，
        # 並實作對應的事件 handler 方法。
        # self.cam_group_name = f"pomodoro_{self.device.owner.user_id}"
        # await self.channel_layer.group_add(self.cam_group_name, self.channel_name)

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

        # 2. 若是攝影機設備斷線，清除 Cache 並通知 Vision Manager 停止解析
        if getattr(self, "is_cam", False):
            from django.core.cache import cache

            cam_id = getattr(self, "cam_id", self.device_id)
            await cache.adelete(f"cam_stream_{cam_id}")
            await self.channel_layer.group_send(
                "vision_manager_events",
                {
                    "type": "vision_manager_event",
                    "action": "unregister",
                    "cam_id": cam_id,
                },
            )

        # 3. 斷線時離開群組
        if hasattr(self, "room_group_name"):
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

        # 4. 安全更新資料庫狀態（含 Race Condition 防護）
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
                print(f"DEBUG: 設備 {self.device_id} 已有新連線，跳過離線更新")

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
                    device = await Device.objects.only("last_seen").aget(id=self.device_id)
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

    async def receive_json(self, content: dict[str, Any], **kwargs: Any) -> None:  # type: ignore[override]
        """接收並處理來自 ESP32 的 JSON 訊息。

        負責心跳檢測 (ping/pong) 與攝影機串流位址自我註冊 (stream_info)。
        番茄鐘管理與 AI 分析結果的業務邏輯已移至 pomodoros 模組。

        Args:
            content (dict[str, Any]): 解碼後的 JSON 訊息內容。
            **kwargs (Any): 其他額外關鍵字參數。
        """
        message_type = content.get("type")

        if message_type == "ping":
            # 收到心跳包，更新最後上線時間
            now = timezone.now()
            self._connected_at = now  # 同步更新本地時間戳，用於 disconnect 的 Race Condition 防護
            await Device.objects.filter(id=self.device_id).aupdate(last_seen=now)
            await self.send_json(
                {
                    "type": "pong",
                    "status": "alive",
                    "datetime": self._format_datetime_for_device(),
                }
            )
            print(f"DEBUG: 收到設備 {self.device_id} 的心跳包")

        elif message_type == "stream_info":
            # ESP32-CAM 上報本身的串流位址，將其寫入 Cache 供 pomodoros 模組啟動 Vision Worker 使用
            # 此處為純設備層級的自我註冊，不涉及任何業務邏輯
            print(f"DEBUG: 收到設備 {self.device_id} 的視訊串流資訊: {json.dumps(content)}")
            from django.core.cache import cache

            ip = content.get("ip")
            port = content.get("port", 80)
            path = str(content.get("path", "")).lstrip("/")
            stream_url = f"http://{ip}:{port}/{path}"

            self.cam_id = self.device_id
            self.is_cam = True

            cam_task_data = {
                "user_id": str(self.device.owner.user_id),
                "cam_id": self.cam_id,
                "target_esp32_id": self.cam_id,
                "stream_url": stream_url,
                "task_id": f"task_{self.cam_id}",
            }
            await cache.aset(f"cam_stream_{self.cam_id}", cam_task_data, timeout=86400)
            await self.send_json({"type": "register_cam_ack", "status": "success"})

        else:
            print(f"DEBUG: 收到未知的類型 {message_type}: {json.dumps(content)}")
