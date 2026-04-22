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

def get_application():
    """取得 ASGI 應用程式並加入追蹤日誌"""
    inner_app = ProtocolTypeRouter({
        "http": django_asgi_app,
        "websocket": AuthMiddlewareStack(
            URLRouter(
                devices.routing.websocket_urlpatterns 
                + pomodoros.routing.websocket_urlpatterns
            )
        ),
    })

    async def logged_app(scope, receive, send):
        if scope["type"] == "websocket":
            print(f"📡 [WS-DEBUG] 收到連線請求路徑: {scope['path']}")
        return await inner_app(scope, receive, send)

    return logged_app

application = get_application()