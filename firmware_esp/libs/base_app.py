import uasyncio as asyncio
from libs.abc import ABC, abstractmethod


class BaseApp(ABC):
    """
    ESP32 應用程式基類
    """

    def __init__(self, manager):
        self.manager = manager
        self.name = "Unknown App"
        # ... (icon initialization)
        self.icon = bytearray(
            [
                0xFF, 0xFF, 0x80, 0x01, 0x80, 0x01, 0x8F, 0xF1,
                0x88, 0x11, 0x88, 0x11, 0x88, 0x11, 0x8F, 0xF1,
                0x88, 0x11, 0x88, 0x11, 0x88, 0x11, 0x88, 0x11,
                0x80, 0x01, 0x80, 0x01, 0xFF, 0xFF, 0x00, 0x00,
            ]
        )
        self._loop_task = None

    def log(self, *args):
        """封裝 manager 的 log，自動帶上 App 名稱"""
        self.manager.log(f"[{self.name}]", *args)

    async def on_start(self):
        """當應用程式進入前台時調用。"""
        pass

    async def on_stop(self):
        """當應用程式即將關閉或切換到後台時調用，用於釋放資源。"""
        pass

    async def on_loop(self):
        """前台主循環。當應用被切換走時，AppManager 會主動 Cancel 此任務。"""
        while True:
            await asyncio.sleep(1)

    async def on_background_loop(self):
        """背景主循環。僅 Persistent App 會在系統啟動後持續執行此任務。"""
        while True:
            await asyncio.sleep(3600)  # 預設休眠，子類可覆寫

    def handle_input(self, button_id: int, is_long_press: bool = False):
        """
        處理按鍵事件。
        :param button_id: 13 或 4
        :param is_long_press: 是否為長按 (AppManager 識別)
        """
        pass

    async def stop(self):
        """
        系統調用的統一停止介面。
        會觸發 on_stop 並取消當前的前台任務。
        """
        print(f"[APP] Stopping {self.name}...")
        await self.on_stop()
        if self._loop_task:
            self._loop_task.cancel()
            self._loop_task = None
