# devices/routing.py
from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r"^devices/ws/pairing/?$", consumers.DevicePairingConsumer.as_asgi()),  # type: ignore
    re_path(r"^devices/ws/status/(?P<chip_id>\w+)/?$", consumers.DeviceStatusConsumer.as_asgi()),  # type: ignore
]
