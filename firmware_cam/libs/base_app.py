import uasyncio as asyncio
from libs.abc import ABC, abstractmethod


class BaseApp(ABC):
    """ESP32-CAM 應用程式基類（無 UI 版本）

    提供統一的應用生命週期管理介面，所有 App 都必須繼承此類。
    與 firmware_esp 版本的差異：移除了 icon、display 等 UI 相關邏輯。
    """

    def __init__(self, manager):
        self.manager = manager
        self.name = "Unknown App"
        self._loop_task = None

    def log(self, *args):
        """封裝 manager 的 log，自動帶上 App 名稱"""
        self.manager.log(f"[{self.name}]", *args)

    async def on_start(self):
        """當應用程式啟動時調用。"""
        pass

    async def on_stop(self):
        """當應用程式即將關閉時調用，用於釋放資源。"""
        pass

    async def on_loop(self):
        """前台主循環。CAM 板無 UI，通常不使用此方法。"""
        while True:
            await asyncio.sleep(1)

    async def on_background_loop(self):
        """背景主循環。系統啟動後根據配置持續執行此任務。"""
        while True:
            await asyncio.sleep(3600)

    async def stop(self):
        """系統調用的統一停止介面。

        會觸發 on_stop 並取消當前的前台任務。
        """
        print(f"[APP] Stopping {self.name}...")
        await self.on_stop()
        if self._loop_task:
            self._loop_task.cancel()
            self._loop_task = None
