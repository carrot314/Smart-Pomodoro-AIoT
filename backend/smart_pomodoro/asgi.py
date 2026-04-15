"""
ASGI config for smart_pomodoro project.
"""

import os

import devices.routing
import pomodoros.routing
from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "smart_pomodoro.settings")

# 1. 必須先載入 Django 核心 (順序絕不能變)
django_asgi_app = get_asgi_application()


# import accounts.routing  <-- 如果未來有 accounts app 的 ws 路由

application = ProtocolTypeRouter(
    {
        # 傳統的 HTTP 請求
        "http": django_asgi_app,
        # WebSocket 請求
        "websocket": AuthMiddlewareStack(
            URLRouter(
                # 🌟 完美解法：直接把所有 App 的路由列表「串接」起來！
                # 這樣寫既符合模組化，型別檢查器 (Pyright) 也完全不會報錯
                devices.routing.websocket_urlpatterns + pomodoros.routing.websocket_urlpatterns
                # + accounts.routing.websocket_urlpatterns  <-- 未來就這樣串接
            )
        ),
    }
)
