from .wifi_app import WifiApp
from .ws_app import WsApp
from .mjpeg_app import MjpegApp
from .register_app import RegisterApp

# 啟用的應用程式清單及其載入順序
ENABLED_APPS = [
    WifiApp,
    WsApp,
    MjpegApp,
    RegisterApp,
]
