# devices/views.py
from __future__ import annotations

# devices/views.py 節錄
import socket
import subprocess
import sys
from typing import cast

from django.conf import settings
from django.db.models import QuerySet
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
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
            sock.sendto(command.encode('utf-8'), ('127.0.0.1', self.CONTROL_PORT))
            
            if command == "PING":
                data, _ = sock.recvfrom(1024)
                return data.decode('utf-8')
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
        
        [DEBUG] 暫時開放給所有登入使用者查看，以排除帳號歸屬權導致的顯示問題。
        """
        # return Device.objects.filter(owner=self.request.user)
        return Device.objects.all()

    @action(detail=False, methods=["get"], url_path=r"check_key/(?P<chip_id>[^/.]+)", permission_classes=[AllowAny])
    def check_key(self, request: Request, chip_id: str = None) -> Response:
        """供 ESP32 查詢認證金鑰的 API 端點
        
        Args:
            request (Request): Django REST Framework 的請求物件。
            chip_id (str): 裝置芯片 ID。

        Returns:
            Response: 包含狀態與金鑰的 JSON。
        """
        try:
            device = Device.objects.get(id=chip_id)
            return Response({"status": "success", "key": device.key})
        except Device.DoesNotExist:
            return Response({"status": "error", "message": "Device not found"}, status=404)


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
