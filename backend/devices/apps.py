# devices/apps.py
import os
import socket
import subprocess
import sys

from django.apps import AppConfig
from django.conf import settings


class DevicesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name: str = 'devices'
    verbose_name = "邊緣設備"

    def ready(self) -> None:
        if 'runserver' not in sys.argv and 'gunicorn' not in sys.argv[0]:
            return
        # 防止 Django runserver 執行兩次
        if 'runserver' in sys.argv and os.environ.get('RUN_MAIN') != 'true':
            return


        # TODO: 廣播服務腳本路徑，將來需將此規範化為配置文件
        script_path = settings.BASE_DIR / 'devices/broadcaster.py'

        # TODO: 接收 Django 指令的本機通訊埠，將來需將此規範化為配置文件
        control_port = 50001
        
        is_running = False
        sock: socket.socket | None = None  # 先初始化為 None
        
        # 探測是否已經有廣播服務活著
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(0.5)
            sock.sendto(b"PING", ('127.0.0.1', control_port))
            data, _ = sock.recvfrom(1024)
            if data.decode('utf-8') == "PONG":
                is_running = True
        except Exception:
            pass
        finally:
            if sock is not None:  # 確保 sock 有被綁定才關閉
                sock.close()

        if not is_running:
            print("=> Django 啟動中，連帶啟動 IoT 廣播服務...")
            subprocess.Popen([sys.executable, str(script_path)])