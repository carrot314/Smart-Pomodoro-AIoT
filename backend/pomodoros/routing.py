# pomodoros/routing.py
from django.urls import path

from pomodoros import consumers

websocket_urlpatterns = [
    path("pomodoros/ws/timer/", consumers.PomodoroConsumer.as_asgi()),  # type: ignore
]
