# devices/views.py
from __future__ import annotations

import os
import signal
import subprocess
import sys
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

    # 利用 BASE_DIR 動態取得專案根目錄
    SCRIPT_PATH = settings.BASE_DIR / "devices/broadcaster.py"
    PID_FILE = settings.BASE_DIR / "devices/broadcaster.pid"
    permission_classes = [IsAuthenticated]

    @BroadcastSchema.broadcast_get_schema
    def get(self, request: Request) -> Response:
        """查詢廣播服務是否正在運行

        檢查廣播背景腳本的 PID 檔案是否存在，
        藉此判斷系統當前是否正處於允許配對的廣播狀態。

        Args:
            request (Request): Django REST Framework 的請求物件。

        Returns:
            Response: 包含布林狀態的 Response 物件。
        """
        is_running = os.path.exists(self.PID_FILE)
        return Response({"is_broadcasting": is_running})

    @BroadcastSchema.broadcast_post_schema
    def post(self, request: Request) -> Response:
        """啟動或停止 UDP 廣播腳本

        透過傳入的 action (`start` 或 `stop`) 去控制背景程序的運行狀態。

        Args:
            request (Request): Django REST Framework 的請求物件，包含 `action` 來控制啟動/停止。

        Returns:
            Response: 操作成功的訊息與狀態碼。
        """
        data = cast(dict, request.data)
        action: str | None = data.get("action")

        if action == "start":
            if os.path.exists(self.PID_FILE):
                return Response({"status": "廣播已經在執行中"}, status=400)

            process = subprocess.Popen([sys.executable, str(self.SCRIPT_PATH)])

            with open(self.PID_FILE, "w") as f:
                f.write(str(process.pid))

            return Response({"status": "廣播已啟動", "pid": process.pid})

        elif action == "stop":
            if not os.path.exists(self.PID_FILE):
                return Response({"status": "廣播目前沒有在執行"}, status=400)

            try:
                with open(self.PID_FILE) as f:
                    pid = int(f.read())
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            finally:
                if os.path.exists(self.PID_FILE):
                    os.remove(self.PID_FILE)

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
