from django.conf import settings
from django.urls import include, path
from django.views.generic import TemplateView
from rest_framework.routers import DefaultRouter

from . import views
from .views import TagStatsView

app_name = "pomodoros"

router = DefaultRouter()
# NOTE: tags 必須註冊在空前綴之前，否則 r"" 會將 "tags" 當作 PK 攔截
router.register(r"tags", views.TagView, basename="tag")
router.register(r"", views.PomodoroView, basename="pomodoro")
urlpatterns = []

if settings.DEBUG:
    urlpatterns += [
        path(
            "ws-test/",
            TemplateView.as_view(template_name="pomodoros/timer_test.html"),
            name="ws-test",
        )
    ]

urlpatterns += [
    path(
        "ws-doc/timer/",
        views.PomodoroTimerWsDoc.as_view(),
        name="ws-doc-timer",
    ),
    path(
        "device-upload/",
        views.DeviceUploadPomodoroView.as_view(),
        name="device-upload",
    ),
    # ── 儀表板統計 API ──────────────────────────────────
    path(
        "summary/",
        views.PomodoroSummaryView.as_view(),
        name="summary",
    ),
    path(
        "streak/",
        views.PomodoroStreakView.as_view(),
        name="streak",
    ),
    path(
        "heatmap/",
        views.PomodoroHeatmapView.as_view(),
        name="heatmap",
    ),
    path(
        "rebuild-stats/",
        views.PomodoroRebuildStatsView.as_view(),
        name="rebuild-stats",
    ),
    # ── 標籤統計 API ─────────────────────
    path(
        "tags/stats/",
        TagStatsView.as_view(),
        name="tag-stats",
    ),
    path("", include(router.urls)),
]
