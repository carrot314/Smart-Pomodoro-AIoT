# devices/consumers.py
import asyncio
import json
import socket
from pathlib import Path
from typing import Any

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
        # 背景任務會定期檢查 last_seen，若設備不正常斷電沒有發送 Ping，此任務將主動關閉連線。
        self._watchdog_task = asyncio.create_task(self._heartbeat_watchdog())

        # 9. 加入專屬的分析結果推播群組
        # 將此 WebSocket 連線加入裝置所屬使用者的群組 (cam_result_<user_id>)，
        # 以便接收來自背景 Worker 發布的 cam_result 事件。
        self.cam_group_name = f"cam_result_{self.device.owner.pk}"
        await self.channel_layer.group_add(self.cam_group_name, self.channel_name)

        # 加入全局設備狀態廣播群組 (供 Manager 重啟時發送 request)
        await self.channel_layer.group_add("device_status_clients", self.channel_name)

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
        # 取消心跳看門狗背景任務
        if hasattr(self, "_watchdog_task"):
            self._watchdog_task.cancel()
            try:
                await self._watchdog_task
            except asyncio.CancelledError:
                pass

        # 退出 AI 分析結果群組 (Channels Layer 資源釋放)
        if hasattr(self, "cam_group_name"):
            await self.channel_layer.group_discard(
                self.cam_group_name, self.channel_name
            )

        # 若是攝像頭設備，通知 Vision Manager 回收資源
        if getattr(self, "is_cam", False):
            await self.channel_layer.group_send(
                "vision_manager_events",
                {
                    "type": "vision_manager_event",
                    "action": "unregister",
                    "cam_id": getattr(self, "cam_id", self.device_id),
                },
            )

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

    async def cam_result(self, event: dict[str, Any]) -> None:
        """事件處理：接收從 Django Channels Layer 廣播過來的攝影機分析結果。

        由背景 AI 進程 (FatigueDetector) 呼叫 group_send 觸發，
        將結果數據直接送往相符的 WebSocket 客戶端。

        Args:
            event (dict[str, Any]): Channel Layer 傳送過來的事件封包。
        """
        # data 字典內涵蓋了由 AI 以 JSON 序列化傳送過來的疲勞特徵，格式範例如下：
        # {
        #     "task_id": "task_a0b7652c9738",       # 進行中的任務 ID
        #     "cam_id": "a0b7652c9738",             # 影像來源設備 ID
        #     "user_id": "1",                       # 裝置擁有者 DB ID
        #     "target_device": "a0b7652c9738",      # 預計推播對象 ESP32 ID
        #     "event_type": 21,                     
        # 狀態代碼 (10: 正常, 20: 無人臉, 21: 睡覺, 22: 打哈欠)
        #     "event_name": "Sleeping",             # 該代碼對應的可讀名稱
        #     "confidence": 0.85,                   # 此分析狀態的信心度/特徵指數
        #     "timestamp": 123456789.0              # 成果產出的時間戳
        # }
        data = event.get("data", {})

        # 1. 確認該推播是針對這台設備的
        # 因為同一個 user 可能擁有多個 ESP32 設備，所以需要核對 target_device。
        target_esp32_id = data.get("target_device")
        print(f"DEBUG: [{data.get("timestamp")}]人物狀態: {data.get('event_name')}")
        if target_esp32_id == self.device_id or not target_esp32_id:
            # NOTE: 若需進行「二次邏輯處理」(例如：將打瞌睡紀錄寫入 DB、扣減番茄鐘點數等)，
            # 應在此處透過 `event_code = data.get("event_type")` 進行特徵碼攔截與實作呼叫。

            # 2. 將分析成果推送到前端實體硬體上 (以觸發蜂鳴器或中斷動作)
            await self.send_json({"type": "cam_result", "data": data})

    async def receive(
        self,
        text_data: str | None = None,
        bytes_data: bytes | None = None,
        **kwargs: Any,
    ) -> None:
        """接收並覆寫底層的方法來進行流量分流。

        將一般純文字 JSON 處理路由到 receive_json，
        若判定為二進制資料，則轉交給 _save_jpeg_frame 處理做為影像儲存用途。

        Args:
            text_data (str | None, optional): 接收到的文字封包。預設為 None。
            bytes_data (bytes | None, optional): 接收到的二進制資料封包。預設為 None。
            **kwargs (Any): 其他可能由底層傳遞過來的關鍵字參數。
        """
        if bytes_data:
            # 收到二進制流，代表是 ESP32 傳來的 JPEG 影像
            await self._save_jpeg_frame(bytes_data)
        elif text_data:
            # 收到文字，呼叫父類別方法，讓它自動轉成 dict 並觸發 self.receive_json
            await super().receive(text_data=text_data, **kwargs)

    async def _save_jpeg_frame(self, bytes_data: bytes) -> None:
        """將接收到的 JPEG 二進制資料非同步存入 MEDIA_ROOT/temp 中。

        檔案名稱以時間戳與 device_id 命名，例如: media/temp/143522123_a0b7652c9738.jpg。
        透過 asyncio.to_thread 避免檔案系統 I/O 阻塞 Channel 事件迴圈。

        Args:
            bytes_data (bytes): 二進制 JPEG 影像資料。
        """
        # 1. 取得目錄路徑 (確保 temp 資料夾存在)
        temp_dir = Path(settings.MEDIA_ROOT) / "temp"

        # 2. 設定目標檔案路徑
        file_path = (
            # temp_dir / f"{timezone.now().strftime('%H%M%S%f')}_{self.device_id}.jpg"
            temp_dir
            / f"{self.device_id}.jpg"
        )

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

    def _write_file_sync(
        self, temp_dir: Path, file_path: Path, bytes_data: bytes
    ) -> None:
        """實際執行硬碟寫入的同步函數。

        為求效能與安全性而獨立出來供 asyncio.to_thread 調用。

        Args:
            temp_dir (Path): 存放暫存檔資料夾的絕對路徑。
            file_path (Path): 目標要寫入檔案的絕對路徑。
            bytes_data (bytes): 二進制 JPEG 影像資料內容。
        """
        # 確保資料夾存在 (exist_ok=True 避免重複建立報錯)
        temp_dir.mkdir(parents=True, exist_ok=True)

        # 覆寫模式 (wb) 儲存最新的一張畫面
        with open(file_path, "wb") as f:
            f.write(bytes_data)

    async def receive_json(self, content: dict[str, Any], **kwargs: Any) -> None:  # type: ignore[override]
        """接收並處理來自 ESP32 的 JSON 訊息。

        核心分流負責心跳檢測 ('ping')、番茄鐘操作 ('pomodoro_started', 'pomodoro_updated')，
        及 ESP32-CAM 特有的影像串流註冊訊號 ('stream_info')。

        Args:
            content (dict[str, Any]): 解碼後的 JSON 訊息內容。
            **kwargs (Any): 其他額外關鍵字參數。
        """
        message_type = content.get("type")

        if message_type == "ping":
            # 收到心跳包，更新最後上線時間
            now = timezone.now()
            self._connected_at = (
                now  # 同步更新本地時間戳，用於 disconnect 的 Race Condition 防護
            )
            await Device.objects.filter(id=self.device_id).aupdate(last_seen=now)
            await self.send_json(
                {
                    "type": "pong",
                    "status": "alive",
                    "datetime": self._format_datetime_for_device(),
                }
            )
            print(f"DEBUG: 收到設備 {self.device_id} 的心跳包")

        # 情境 A：ESP32 按下硬體上的開始鍵
        # 當從實體按鈕啟動番茄鐘時，需建立資料庫新紀錄，並取得回傳的唯一 pomodoro_id 供後續更新使用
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

        # 情境 B：ESP32 進行番茄鐘的狀態切換
        # 例如倒數 25 分鐘結束自動進入 5 分鐘休息狀態時，將目前的成果與狀態推播並更新至後端資料庫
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

        # 情境 C：ESP32-CAM 註冊視訊串流位址供後端 AI Worker 抓取解析
        # 設備開機連線後，透過 WS 發送本身的 IP 與攝影機 Port。
        # 我們將其存入 Redis 的 active_cams 表中，讓 Manager 得知有新相機上線並分配 Worker 子程序。
        elif message_type == "stream_info":
            print(
                f"DEBUG: 收到設備 {self.device_id} 的視訊串流資訊: {json.dumps(content)}"
            )
            ip = content.get("ip")
            port = content.get("port", 80)
            path = str(content.get("path", "")).lstrip("/")
            stream_url = f"http://{ip}:{port}/{path}"

            cam_id = self.device_id
            target_esp32_id = self.device_id

            self.is_cam = True
            self.cam_id = cam_id

            task_data = {
                "user_id": str(self.device.owner.pk),
                "cam_id": cam_id,
                "target_esp32_id": target_esp32_id,
                "stream_url": stream_url,
                "task_id": f"task_{cam_id}",
            }
            self._cam_task_data = task_data
            await self.channel_layer.group_send(
                "vision_manager_events",
                {
                    "type": "vision_manager_event",
                    "action": "register",
                    "cam_id": cam_id,
                    "data": task_data,
                },
            )

            await self.send_json({"type": "register_cam_ack", "status": "success"})
        else:
            print(f"DEBUG: 收到未知的類型 {message_type}: {json.dumps(content)}")

    async def vision_manager_started(self, event: dict[str, Any]) -> None:
        """事件處理：當背景 Manager 重啟時，通知現有攝影機連線重發註冊資訊。"""
        if getattr(self, "is_cam", False) and hasattr(self, "_cam_task_data"):
            await self.channel_layer.group_send(
                "vision_manager_events",
                {
                    "type": "vision_manager_event",
                    "action": "register",
                    "cam_id": getattr(self, "cam_id", self.device_id),
                    "data": self._cam_task_data,
                },
            )
