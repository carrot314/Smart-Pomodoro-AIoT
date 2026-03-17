import os
import subprocess
import sys

from django.apps import AppConfig
from django.conf import settings


class DevicesConfig(AppConfig):
    """邊緣設備應用程式設定。

    負責配置 devices 這個應用程序的各種元資料，
    以及在啟動時掛載設備需要的廣播服務。
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name: str = 'devices'
    verbose_name = "邊緣設備"

    def ready(self) -> None:
        """應用程式載入就緒時執行的處理常式

        負責啟動與網頁並行的 IoT 廣播服務，
        只有在使用開發伺服器或 Gunicorn 運行的時候才會啟動這個進程，
        避免其他管理命令重複觸發廣播服務。

        Returns:
            None
        """
        if 'runserver' not in sys.argv and 'gunicorn' not in sys.argv[0]:
            return

        script_path = settings.BASE_DIR / 'devices/broadcaster.py'
        pid_file = settings.BASE_DIR / 'devices/broadcaster.pid'

        is_running = False

        # 1. 如果 PID 檔案存在，檢查該行程是否真的活著
        if os.path.exists(pid_file):
            try:
                with open(pid_file) as f:
                    pid = int(f.read().strip())
                
                # os.kill(pid, 0) 不會真的殺死行程，而是用來探測行程是否存在
                os.kill(pid, 0)
                is_running = True
            except (ProcessLookupError, ValueError):
                # 行程已經死了 (殭屍 PID 檔)，或者檔案內容損壞
                print("=> 發現過期的 PID 檔案，正在清除...")
                os.remove(pid_file)

        # 2. 如果行程沒在跑，就啟動它
        if not is_running:
            print("=> Django 啟動中，連帶啟動 IoT 廣播服務...")
            process = subprocess.Popen([sys.executable, str(script_path)])
            with open(pid_file, 'w') as f:
                f.write(str(process.pid))