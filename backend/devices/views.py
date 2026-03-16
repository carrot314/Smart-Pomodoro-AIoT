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

from devices.docs import BroadcastSchema, DeviceSchema
from devices.filters import DeviceFilter
from devices.models import Device
from devices.serializers import DeviceSerializer

# 利用 BASE_DIR 動態取得專案根目錄
SCRIPT_PATH = settings.BASE_DIR / "devices/broadcaster.py"
PID_FILE = settings.BASE_DIR / "devices/broadcaster.pid"


class BroadcastControlView(APIView):
    """用來手動控制 UDP 廣播的開關 API"""

    permission_classes = [IsAuthenticated]

    @BroadcastSchema.broadcast_get_schema
    def get(self, request: Request) -> Response:
        """查詢廣播服務是否正在運行"""
        is_running = os.path.exists(PID_FILE)
        return Response({"is_broadcasting": is_running})

    @BroadcastSchema.broadcast_post_schema
    def post(self, request: Request) -> Response:
        """啟動或停止 UDP 廣播腳本"""
        data = cast(dict, request.data)
        action: str | None = data.get("action")

        if action == "start":
            if os.path.exists(PID_FILE):
                return Response({"status": "廣播已經在執行中"}, status=400)

            process = subprocess.Popen([sys.executable, str(SCRIPT_PATH)])

            with open(PID_FILE, "w") as f:
                f.write(str(process.pid))

            return Response({"status": "廣播已啟動", "pid": process.pid})

        elif action == "stop":
            if not os.path.exists(PID_FILE):
                return Response({"status": "廣播目前沒有在執行"}, status=400)

            try:
                with open(PID_FILE) as f:
                    pid = int(f.read())
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            finally:
                if os.path.exists(PID_FILE):
                    os.remove(PID_FILE)

            return Response({"status": "廣播已停止"})

        return Response({"error": "無效的指令"}, status=400)


@DeviceSchema.device_list_schema
class DeviceListView(viewsets.ModelViewSet):
    """裝置管理的 CRUD ViewSet，所有操作都需要登入認證。"""

    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    filterset_class = DeviceFilter

    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer: DeviceSerializer) -> None:
        """攔截存檔動作，強制把 owner 綁定為當前發送請求的使用者。"""
        serializer.save(owner=self.request.user)

    def get_queryset(self) -> QuerySet[Device]:  # type: ignore[override]
        """覆寫此方法，只撈出屬於當前登入者的裝置。"""
        return Device.objects.filter(owner=self.request.user)
