from django.urls import include, path
from rest_framework.routers import DefaultRouter

from devices import views

app_name = "devices"

router = DefaultRouter()
router.register(r"", views.DeviceListView, basename="device")

urlpatterns = [
    path("", include(router.urls)),
    path("check_key/<str:device_id>/", views.DeviceCheckKeyView.as_view(), name="check_key"),
    path("broadcast/", views.BroadcastControlView.as_view(), name="broadcast"),
    # 【純文件用】WS 協議說明端點，不會被真實呼叫
    path("ws/pairing/docs/", views.DevicePairingWsDoc.as_view(), name="ws-pairing-doc"),
    path(
        "ws/status/<str:device_id>/docs/",
        views.DeviceStatusWsDoc.as_view(),
        name="ws-status-doc",
    ),
]
