import os
import signal
import subprocess

from django.conf import settings
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

# 利用 BASE_DIR 動態取得專案根目錄
SCRIPT_PATH = settings.BASE_DIR / "devices/broadcaster.py"
PID_FILE = settings.BASE_DIR / "devices/broadcaster.pid"


class BroadcastControlView(APIView):
    """
    用來手動控制 UDP 廣播的開關 API
    """
    # 建議加上權限，只有登入的使用者(或管理員)可以操控
    permission_classes = [IsAuthenticated]

    def get(self, request):
        is_running = os.path.exists(PID_FILE)
        return Response({"is_broadcasting": is_running})

    def post(self, request):
        action = request.data.get("action")

        if action == "start":
            if os.path.exists(PID_FILE):
                return Response({"status": "廣播已經在執行中"}, status=400)

            # 使用 sys.executable 確保用的是當前虛擬環境的 Python
            import sys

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
