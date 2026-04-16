from abc import ABC

import uasyncio as asyncio


class BaseApp(ABC):
    """
    ESP32 應用程式基類

    子類應定義以下類別屬性（Class Attributes）供選單在未實例化就會接自讀取：
      - name (str)      : 選單顯示名稱
      - icon (bytearray): 16x16 MONO_HLSB 位圖圖標
    """

    # 類別屬性預設値（fallback）：子類必須在類別層線覆寫
    name: str = "Unknown App"
    icon: bytearray = bytearray(
        [
            0xFF, 0xFF, 0x80, 0x01, 0x80, 0x01, 0x8F, 0xF1,
            0x88, 0x11, 0x88, 0x11, 0x88, 0x11, 0x8F, 0xF1,
            0x88, 0x11, 0x88, 0x11, 0x88, 0x11, 0x88, 0x11,
            0x80, 0x01, 0x80, 0x01, 0xFF, 0xFF, 0x00, 0x00,
        ]
    )

    def __init__(self, manager):
        self.manager = manager
        self._loop_task = None

    def log(self, *args):
        """封裝 common 的 log，自動帶上 App 名稱"""
        from common import log as common_log
        common_log(f"[{self.name}]", *args)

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

    def handle_ws_event(self, data: dict) -> None:
        """處理來自 WebSocket 路由分發的遠端事件。

        當 WsApp 收到伺服器推送的訊息，且該訊息的 type 在路由表中
        對應到本 App 時，WsApp 會呼叫此方法將事件資料傳入。

        子類可覆寫此方法以實現具體的事件處理邏輯。
        基類預設為空操作 (no-op)。

        Args:
            data (dict): 來自伺服器的完整 JSON 訊息內容。
        """
        pass

    def handle_input(self, button_id: int, is_long_press: bool = False):
        """處理按鍵事件。

        Args:
            button_id (int): 按鍵 ID（13=Next, 4=Select）。
            is_long_press (bool): 是否為長按 (AppManager 識別)。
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
