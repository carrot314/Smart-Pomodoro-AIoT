from channels.generic.websocket import AsyncJsonWebsocketConsumer


class PomodoroConsumer(AsyncJsonWebsocketConsumer):

    async def connect(self) -> None:
        """處理 WebSocket 連線建立
        """
        # self.timer = PomodoroTimer()
        pass
    async def disconnect(self, code: int) -> None:
        """處理 WebSocket 連線關閉
        """
        pass