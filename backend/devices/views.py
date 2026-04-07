# devices/views.py
from __future__ import annotations

import socket
import subprocess
import sys
from datetime import datetime

# devices/views.py 節錄
from typing import cast

from django.conf import settings
from django.db.models import QuerySet
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from devices.docs import BroadcastSchema, DeviceSchema, WsSchema
from devices.filters import DeviceFilter
from devices.models import Device
from devices.serializers import DeviceRegisterSerializer, DeviceSerializer


class BroadcastControlView(APIView):
    """用來手動控制 UDP 廣播的開關 API"""

    # TODO: 廣播服務腳本路徑，將來需將此規範化為配置文件
    SCRIPT_PATH = settings.BASE_DIR / "devices/broadcaster.py"

    # TODO: 接收 Django 指令的本機通訊埠，將來需將此規範化為配置文件
    CONTROL_PORT = 50001
    permission_classes = [IsAuthenticated]

    def _send_command(self, command: str, timeout: float = 0.5) -> str | None:
        """發送 UDP 指令給背景服務並等待回應"""
        sock: socket.socket | None = None  # 先初始化為 None
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(timeout)
            sock.sendto(command.encode("utf-8"), ("127.0.0.1", self.CONTROL_PORT))

            if command == "PING":
                data, _ = sock.recvfrom(1024)
                return data.decode("utf-8")
            return "SENT"
        except (TimeoutError, ConnectionRefusedError, OSError):
            return None
        finally:
            if sock is not None:  # 確保 sock 有被綁定才關閉
                sock.close()

    @BroadcastSchema.broadcast_get_schema
    def get(self, request: Request) -> Response:
        # 真實檢查：發送 PING，有收到 PONG 才是真的在跑
        is_running = self._send_command("PING") == "PONG"
        return Response({"is_broadcasting": is_running})

    @BroadcastSchema.broadcast_post_schema
    def post(self, request: Request) -> Response:
        data = cast(dict, request.data)
        action = data.get("action")

        if action == "start":
            if self._send_command("PING") == "PONG":
                return Response({"status": "廣播已經在執行中"}, status=400)

            # 啟動腳本 (腳本內的 bind() 會確保不會重複啟動)
            subprocess.Popen([sys.executable, str(self.SCRIPT_PATH)])
            return Response({"status": "廣播已啟動"})

        elif action == "stop":
            if self._send_command("PING") != "PONG":
                return Response({"status": "廣播目前沒有在執行"}, status=400)

            # 傳送優雅停止指令
            self._send_command("STOP")
            return Response({"status": "廣播已停止"})

        return Response({"error": "無效的指令"}, status=400)


@DeviceSchema.device_list_schema
class DeviceListView(viewsets.ModelViewSet):
    """裝置管理的 CRUD ViewSet，所有操作都需要登入認證。"""

    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    filterset_class = DeviceFilter

    permission_classes = [IsAuthenticated]

    def get_serializer_class(self) -> type[DeviceRegisterSerializer | DeviceSerializer]:  # type: ignore[override]
        """根據請求方法動態切換使用的 Serializer

        若是 `create` 操作（ POST），則使用包含新增邏輯的 DeviceRegisterSerializer，
        否則僅使用一般展示資料的 DeviceSerializer。

        Returns:
            type[DeviceRegisterSerializer | DeviceSerializer]: 要使用的序列化器類別。
        """
        if self.action == "create":
            return DeviceRegisterSerializer
        return DeviceSerializer

    def perform_create(self, serializer: DeviceRegisterSerializer) -> None:
        """攔截存檔動作，並強制把 owner 綁定為當前登入的使用者

        Args:
            serializer (DeviceRegisterSerializer): 要進行存檔動作的序列化器。

        Returns:
            None
        """
        serializer.save(owner=self.request.user)

    def get_queryset(self) -> QuerySet[Device]:  # type: ignore[override]
        """覆寫取得 QuerySet 的方法

        Returns:
            QuerySet[Device]: 經過過濾後只屬於當前登入使用者的裝置列表 queryset。
        """
        return Device.objects.filter(owner=self.request.user)


class DeviceCheckKeyView(APIView):
    """
    給 ESP32 輪詢領取 Key 的專用端點。
    不需登入認證，但限制每台設備只能成功領取一次 Key。
    """

    authentication_classes = []  # 關閉身分驗證
    permission_classes = []  # 關閉權限檢查

    @DeviceSchema.device_check_key_schema
    def get(self, request: Request, device_id: str) -> Response:
        # chip_id = request.query_params.get("chip_id")

        if not device_id:
            return Response({"error": "缺少 chip_id 參數"}, status=400)

        # 嘗試在資料庫尋找這台設備 (前提是前端已經呼叫 POST /devices/ 完成註冊了)
        device = Device.objects.filter(id=device_id).first()

        if not device:
            # 前端尚未審核建檔，請 ESP32 繼續等
            return Response({"status": "pending"}, status=200)

        if device.is_provisioned:
            # 已經被領走過了，拒絕再次提供 Key (防禦盲猜攻擊)
            return Response(
                {
                    "status": "already_provisioned",
                    "error": "此設備的 Key 已被領取。若需重新配對，請在後台刪除設備後重試。",
                },
                status=403,
            )

        # 首次領取成功：回傳 Key 並立即將狀態標記為已領取 (閱後即焚)
        device.is_provisioned = True
        device.save(update_fields=["is_provisioned"])  # 只更新這個欄位提升效能

        return Response({"status": "success", "key": device.key}, status=200)


class DevicePairingWsDoc(APIView):
    """
    【純文件用】設備配對 WebSocket 協議說明。

    此 View 不會處理任何真實請求，僅用於在 Swagger UI 中展示
    `ws://` 端點的連線說明與資料結構。
    """

    @WsSchema.device_pairing_ws_schema
    def get(self, request: Request) -> Response:  # pragma: no cover
        """產生 Swagger API 文件

        這個端點永遠不會被實際請求，僅作為 drf-spectacular 在產生文檔時讀取結構使用。

        Args:
            request (Request): Django REST Framework 的請求物件。

        Returns:
            Response: 空的 Response 物件。
        """
        return Response()


class DeviceStatusWsDoc(APIView):
    """
    【純文件用】設備狀態 WebSocket 協議說明。

    此 View 不會處理任何真實請求，僅用於在 Swagger UI 中展示
    `ws://` 端點的連線說明與資料結構。
    """

    @WsSchema.device_status_ws_schema
    def get(self, request: Request, device_id: str) -> Response:  # pragma: no cover
        """產生 Swagger API 文件

        這個端點永遠不會被實際請求，僅作為 drf-spectacular 在產生文檔時讀取結構使用。

        Args:
            request (Request): Django REST Framework 的請求物件。
            device_id (str): 設備 ID (URL 路徑參數)。

        Returns:
            Response: 空的 Response 物件。
        """
        return Response()

# 請將這些 import 放在檔案最上方，或與原本的 import 整併
from pathlib import Path

from django.conf import settings
from rest_framework.parsers import BaseParser
from rest_framework.views import APIView

# --- 新增在 views.py 的最下方 ---

class RawJPEGParser(BaseParser):
    """
    自定義解析器：告訴 DRF 不要去解析 JSON，
    直接把 image/jpeg 的二進制資料原封不動交給我們。
    """
    media_type = 'image/jpeg'

    def parse(self, stream, media_type=None, parser_context=None):
        return stream.read()


class UploadFrameView(APIView):
    """
    接收 ESP32 透過 HTTP POST 傳來的視訊流單張影格
    """
    
    # 🔥 核心關鍵 1：徹底關閉 DRF 的身分驗證與權限檢查 (解決 401 錯誤)
    authentication_classes = [] 
    permission_classes = []
    
    # 🔥 核心關鍵 2：使用自定義的二進制解析器 (解決潛在的 415 錯誤)
    parser_classes = [RawJPEGParser]

    def post(self, request: Request) -> Response:
        # 從 Header 提取設備 ID
        device_id = request.headers.get("X-Device-ID")
        
        if not device_id:
            return Response({"error": "缺少 X-Device-ID 標頭"}, status=400)

        # 確保 media/temp 目錄存在
        temp_dir = Path(settings.MEDIA_ROOT) / "temp"
        temp_dir.mkdir(parents=True, exist_ok=True)

        # 設定儲存路徑 (檔名就是 設備ID.jpg)
        file_path = temp_dir / f"{datetime.now().strftime('%H%M%S%f')}_{device_id}.jpg"
        # file_path = temp_dir / f"{device_id}.jpg"

        # 因為使用了 RawJPEGParser，現在 request.data 裡面裝的就是純二進制圖片資料
        with open(file_path, "wb") as f:
            f.write(request.data)

        # 這裡可以觸發其他後端邏輯！
        # 例如：把 file_path 丟給 AI 模型辨識使用者的專注度

        return Response({"status": "ok"})