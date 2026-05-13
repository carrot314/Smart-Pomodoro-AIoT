import uasyncio as asyncio
import network
import ujson
import urequests
import machine
from base_app import BaseApp
from display_manager import DisplayManager
from common import build_server_url, get_server_config

class SyncApp(BaseApp):
    """手動同步應用程式。
    
    直接讀取 pomo_queue.json 並嘗試上傳所有積壓的紀錄。
    """
    name = "Cloud Sync"
    # 24x24 大圖標 (向上箭頭 + 托盤)
    icon = bytearray([
        0x00, 0x00, 0x00, # Row 0
        0x00, 0x18, 0x00, # Row 1 (Arrow Tip)
        0x00, 0x3C, 0x00, # Row 2
        0x00, 0x7E, 0x00, # Row 3
        0x00, 0xFF, 0x00, # Row 4
        0x01, 0xFF, 0x80, # Row 5
        0x03, 0xFF, 0xC0, # Row 6
        0x07, 0xFF, 0xE0, # Row 7
        0x00, 0x7E, 0x00, # Row 8 (Stem Start)
        0x00, 0x7E, 0x00, # Row 9
        0x00, 0x7E, 0x00, # Row 10
        0x00, 0x7E, 0x00, # Row 11
        0x00, 0x7E, 0x00, # Row 12
        0x00, 0x7E, 0x00, # Row 13
        0x3C, 0x7E, 0x3C, # Row 14 (Tray sides start)
        0x3C, 0x7E, 0x3C, # Row 15
        0x3C, 0x00, 0x3C, # Row 16
        0x3C, 0x00, 0x3C, # Row 17
        0x3C, 0x00, 0x3C, # Row 18
        0x3C, 0x00, 0x3C, # Row 19
        0x3C, 0x00, 0x3C, # Row 20
        0x3F, 0xFF, 0xFC, # Row 21 (Tray bottom)
        0x3F, 0xFF, 0xFC, # Row 22
        0x00, 0x00, 0x00  # Row 23
    ])
    # 16x16 小圖標
    icon_small = bytearray([
        0x00, 0x00, # 0
        0x01, 0x80, # 1 (Tip)
        0x03, 0xC0, # 2
        0x07, 0xE0, # 3
        0x0F, 0xF0, # 4
        0x01, 0x80, # 5 (Stem)
        0x01, 0x80, # 6
        0x01, 0x80, # 7
        0x01, 0x80, # 8
        0x19, 0x98, # 9 (Sides start)
        0x19, 0x98, # 10
        0x19, 0x98, # 11
        0x19, 0x98, # 12
        0x1F, 0xF8, # 13 (Bottom)
        0x1F, 0xF8, # 14
        0x00, 0x00  # 15
    ])

    def __init__(self, manager):
        super().__init__(manager)
        self._is_syncing = False
        self._sync_done = False
        self._result_msg = ""

    async def on_start(self) -> None:
        self._is_syncing = False
        self._sync_done = False
        self._result_msg = "Press R to Sync"

    def handle_input(self, button_id: int, is_long_press: bool = False) -> None:
        if is_long_press:
            return
            
        if button_id == 17 and not self._is_syncing:
            if not self._sync_done:
                self._is_syncing = True

    async def _do_sync(self, dm):
        queue_file = "pomo_queue.json"
        try:
            with open(queue_file, "r") as f:
                queue = ujson.load(f)
        except:
            return 0

        if not queue:
            return 0

        # 準備上傳環境
        try:
            with open("config.json", "r") as f:
                config = ujson.load(f)
            key = config["info"].get("key", "")
            host, _ = get_server_config()
            if not host or not key:
                return -1 # 配置錯誤
        except:
            return -1

        url = build_server_url("http", "/pomodoros/device-upload/")
        headers = {
            "Content-Type": "application/json",
            "X-Device-ID": machine.unique_id().hex(),
            "X-Device-Key": key,
        }

        # HACK: urequests.post() 是阻塞式呼叫，會與 WS socket 競爭 lwIP TCP pool
        # 批量上傳前先主動關閉 WS 連線，釋放 socket 資源，避免 OSError -203
        ws_app = self.manager.get_app("wsapp")
        if ws_app and ws_app.is_connected:
            ws_app.is_connected = False
            try:
                await ws_app.ws_client.close()
            except Exception:
                pass
            await asyncio.sleep_ms(200)

        success_count = 0
        remaining = []

        for i, record in enumerate(queue):
            dm.clear()
            dm.draw_header_centered("Cloud Sync")
            dm.draw_text_centered(f"Uploading {i+1}/{len(queue)}", 36)
            dm.commit()
            
            try:
                # 關鍵：確保 record 格式正確
                resp = urequests.post(url, data=ujson.dumps(record), headers=headers, timeout=8)
                status = resp.status_code
                resp.close()
                
                if status in (200, 201):
                    success_count += 1
                else:
                    remaining.extend(queue[i:])
                    break
            except:
                remaining.extend(queue[i:])
                break

        # 更新檔案
        try:
            with open(queue_file, "w") as f:
                ujson.dump(remaining, f)
        except:
            pass
            
        return success_count

    async def on_loop(self) -> None:
        dm = DisplayManager(self.manager.display)
        
        while True:
            dm.clear()
            dm.draw_header_centered("Sync Records")

            if self._is_syncing:
                wlan = network.WLAN(network.STA_IF)
                if not wlan.isconnected():
                    self._result_msg = "No Wi-Fi!"
                    self._is_syncing = False
                    self._sync_done = True
                else:
                    count = await self._do_sync(dm)
                    if count < 0:
                        self._result_msg = "Config Error"
                    else:
                        self._result_msg = f"Synced {count} items"
                        
                    self._is_syncing = False
                    self._sync_done = True
            else:
                dm.draw_text_centered(self._result_msg, 36)
                if not self._sync_done:
                    dm.draw_text_centered("R: Start", 54)
                else:
                    dm.draw_text_centered("L (Long): Exit", 54)

            dm.commit()
            await asyncio.sleep_ms(100)
