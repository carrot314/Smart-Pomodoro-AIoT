from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = "pomodoros"

router = DefaultRouter()
# NOTE: tags 必須註冊在空前綴之前，否則 r"" 會將 "tags" 當作 PK 攔截
router.register(r"tags", views.TagView, basename="tag")
router.register(r"", views.PomodoroView, basename="pomodoro")

urlpatterns = [
    path("", include(router.urls)),
]
