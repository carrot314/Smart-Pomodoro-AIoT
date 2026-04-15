# devices/routing.py
from django.urls import path

from devices import consumers

websocket_urlpatterns = [
    path("devices/ws/pairing/", consumers.DevicePairingConsumer.as_asgi()),  # type: ignore
    path("devices/ws/status/<str:device_id>/", consumers.DeviceStatusConsumer.as_asgi()),  # type: ignore
]
