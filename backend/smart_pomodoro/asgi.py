import os

from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application

# 導入路由
import devices.routing
import pomodoros.routing

from .middleware import KnoxTokenAuthMiddleware

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "smart_pomodoro.settings")

# 1. 確保 Django 核心先行載入
django_asgi_app = get_asgi_application()

# 2. 合併所有的 WebSocket 路由
combined_urlpatterns = (
    devices.routing.websocket_urlpatterns + 
    pomodoros.routing.websocket_urlpatterns
)

application = ProtocolTypeRouter(
    {
        # 處理標準 HTTP
        "http": django_asgi_app,
        
        # 處理 WebSocket
        "websocket": AuthMiddlewareStack(         # 先用標準的 Session/Cookie 認證 (如果有的話)
            KnoxTokenAuthMiddleware(              # 如果 Session 認證沒過，再嘗試從 URL 檢查 Knox Token
                URLRouter(combined_urlpatterns)
            )
        ),
    }
)