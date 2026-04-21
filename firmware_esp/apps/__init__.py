from .register_app import RegisterApp
from .wifi_app import WifiApp
from .ws_app import WsApp
from .pomodoro_app import PomodoroApp
from .settings_app import SettingsApp
from .sync_app import SyncApp
from .web_app import WebApp

# 這裡定義了會在主菜單中顯示的應用程式及其順序
ENABLED_APPS = [
    PomodoroApp,
    WifiApp,
    WsApp,
    SyncApp,
    SettingsApp,
    WebApp,
    RegisterApp,
]
