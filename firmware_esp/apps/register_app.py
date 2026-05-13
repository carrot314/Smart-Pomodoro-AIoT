import binascii
import socket

import machine
import uasyncio as asyncio
import ujson
import urequests
from base_app import BaseApp
from common import build_server_url
from display_manager import DisplayManager

# NOTE: 後端 UDP 監聽端口（DevicePairingConsumer 使用）
_UDP_BROADCAST_PORT = 50005

# NOTE: 輪詢間隔（秒）- 避免塞爆網路
_POLL_INTERVAL_S = 3


class RegisterApp(BaseApp):
    """設備配對與認證金鑰領取應用程式

    流程：
      1. 透過 UDP 廣播通知後端「我需要被註冊」，廣播內容僅含設備 ID 與類型。
      2. 輪詢後端 HTTP API，等待管理員在 Web 端審核。
      3. 審核通過後，後端回傳 key，寫回 config.json 永久保存。
      4. 完成後自動退出，返回主選單。

    此 App 僅作為前台應用執行（on_loop），不在背景持續運行。
    """

    # 類別屬性：供選單在未實例化時讀取
    name = "Register"
    icon = bytearray(
        [
            0x00, 0x3C, 0x00, 0x00, 0xFF, 0x00, 0x01, 0xC3, 0x80, 0x03, 0x00, 0xC0,
            0x06, 0x00, 0x60, 0x04, 0x18, 0x20, 0x04, 0x18, 0x20, 0x04, 0x18, 0x20,
            0x06, 0x00, 0x60, 0x03, 0x00, 0xC0, 0x01, 0xDB, 0x80, 0x00, 0xFF, 0x00,
            0x00, 0x7E, 0x00, 0x00, 0x3C, 0x00, 0x00, 0x3C, 0x00, 0x00, 0x3C, 0x00,
            0x00, 0x3C, 0x00, 0x00, 0x3C, 0x00, 0x00, 0x3F, 0x00, 0x00, 0x3C, 0x00,
            0x00, 0x3F, 0x00, 0x00, 0x3C, 0x00, 0x00, 0x3C, 0x00, 0x00, 0x00, 0x00,
        ]
    )
    icon_small = bytearray(
        [
            0x00, 0x00, 0x0F, 0xF0, 0x10, 0x08, 0x20, 0x04,
            0x20, 0x04, 0x20, 0x04, 0x10, 0x08, 0x0F, 0xF0,
            0x01, 0x80, 0x01, 0x80, 0x01, 0x80, 0x01, 0xF0,
            0x01, 0x80, 0x01, 0xF0, 0x01, 0x80, 0x00, 0x00,
        ]
    )

    def __init__(self, manager):
        super().__init__(manager)

        # 狀態機
        self._status_msg = "Press SELECT to start"
        self._is_running = False
        self._success = False   # NOTE: 成功寫入 key 後設為 True，由 on_loop 處理後續動作
        self._register_task = None

    def _is_already_registered(self) -> bool:
        """檢查 config.json 內是否已有有效 key（非空字串）"""
        try:
            with open("config.json") as f:
                config = ujson.load(f)
            key = config.get("info", {}).get("key", "")
            return bool(key)
        except Exception:
            return False

    def _save_key_to_config(self, key: str) -> bool:
        """將取得的 key 寫回 config.json 永久保存

        Args:
            key (str): 從後端取得的認證金鑰。

        Returns:
            bool: 寫入成功回傳 True，失敗回傳 False。
        """
        try:
            with open("config.json") as f:
                config = ujson.load(f)
            config["info"]["key"] = key
            with open("config.json", "w") as f:
                ujson.dump(config, f)
            self.log(f"Key written to config.json: {key[:8]}...")
            return True
        except Exception as e:
            self.log(f"Failed to save key: {e}")
            return False

    async def _register_flow(self):
        """配對流程的非同步主體

        發送 UDP 廣播後輪詢 HTTP API，直到取得 key 或被取消。
        廣播內容僅包含設備 ID 與類型，不傳送空 key。
        """
        try:
            with open("config.json") as f:
                config = ujson.load(f)
        except Exception as e:
            self._status_msg = f"Config error: {e}"
            self._is_running = False
            return

        from common import get_server_config

        chip_id = binascii.hexlify(machine.unique_id()).decode()
        device_type = config.get("info", {}).get("type", "unknown")
        
        host, _ = get_server_config()

        if not host:
            self._status_msg = "No server IP in config"
            self._is_running = False
            return

        # NOTE: 廣播 payload 僅包含 id 與 type，不含 key
        broadcast_payload = ujson.dumps({"id": chip_id, "type": device_type})

        # 建立 UDP socket (廣播)
        udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        udp_sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

        api_url = build_server_url("http", f"/devices/check_key/{chip_id}/")
        self.log(f"Starting register for chip: {chip_id}, type: {device_type}")
        self.log(f"Polling: {api_url}")

        try:
            while True:
                # 1. 發送 UDP 廣播（通知後端我需要被配對）
                try:
                    udp_sock.sendto(
                        broadcast_payload.encode(),
                        ("255.255.255.255", _UDP_BROADCAST_PORT),
                    )
                    self._status_msg = "Waiting approval..."
                    self.log("UDP broadcast sent")
                except Exception as e:
                    self.log(f"UDP send error: {e}")
                    self._status_msg = "Broadcast err"

                # 2. 輪詢 HTTP API 檢查是否核發 key
                try:
                    res = urequests.get(api_url)
                    if res.status_code == 200:
                        data = res.json()
                        if data.get("status") == "success" and data.get("key"):
                            new_key = data["key"]
                            res.close()
                            self.log(f"Register success: {new_key[:8]}...")

                            # 3. 寫入 config.json，成功後立即退出輪詢迴圈
                            # NOTE: 不在此處呼叫 exit_to_menu，避免從子任務內部
                            # 呼叫 on_stop 觸發自我 cancel，導致流程紊亂。
                            # 改由 on_loop 偵測 _success 旗標後統一處理。
                            if self._save_key_to_config(new_key):
                                self._success = True
                            else:
                                self._status_msg = "Save failed!"
                            self._is_running = False
                            return  # 無論成功與否，立即停止輪詢
                        else:
                            self.log("Waiting for web approval...")
                    else:
                        self.log(f"HTTP {res.status_code}")
                        self._status_msg = f"HTTP {res.status_code}"
                    res.close()
                except Exception as e:
                    self.log(f"HTTP error: {e}")
                    self._status_msg = "HTTP error"

                await asyncio.sleep(_POLL_INTERVAL_S)

        except asyncio.CancelledError:
            self.log("Register flow cancelled")
            self._status_msg = "Cancelled"
            self._is_running = False
        finally:
            udp_sock.close()

    async def on_start(self) -> None:
        """進入前台時初始化狀態"""
        if self._is_already_registered():
            self._status_msg = "Already registered"
        else:
            self._status_msg = "Press SELECT to start"
        self._is_running = False
        self._success = False
        self._register_task = None

    async def on_stop(self) -> None:
        """離開前台時停止配對流程"""
        if self._register_task and not self._register_task.done():
            self._register_task.cancel()
            try:
                await self._register_task
            except asyncio.CancelledError:
                pass
        self._register_task = None
        self._is_running = False

    async def on_loop(self) -> None:
        """前台 UI 渲染主循環

        負責渲染三種狀態：閒置、執行中、成功。
        成功後主動重啟 ws_app 背景任務並返回主選單。

        雙色 OLED 佈局：
          - 黃色區 (0-15) : 標題 "Register"
          - 藍色區 (16-63): 狀態文字 + 訊息 + 按鍵提示
        """
        import time
        dm = DisplayManager(self.manager.display)
        while True:
            # NOTE: 成功狀態由此處統一處理，避免從子任務內部操控生命週期
            if self._success:
                if self.manager.display:
                    dm.clear()
                    # 黃色區：標題
                    dm.draw_header_centered("Register")
                    # 藍色區：成功反白標籤 + 提示
                    dm.draw_banner("Register OK!", 24)
                    dm.draw_text_centered("Starting WS...", 42)
                    dm.commit()
                await asyncio.sleep(2)

                # 重啟 ws_app 背景任務（配對完成後 key 已寫入，ws_app 可正常連線）
                ws_app = self.manager.get_app("wsapp")
                if ws_app:
                    self.log("Restarting ws_app background task...")
                    asyncio.create_task(
                        self.manager._safe_task(
                            ws_app.on_background_loop(), "BG_wsapp"
                        )
                    )

                # 返回主選單（此處由 on_loop 主動呼叫，不在子任務內，安全）
                await self.manager.exit_to_menu()
                return

            if self.manager.display:
                dm.clear()

                # ── 黃色頂欄：標題置中 ──
                dm.draw_header_centered("Register")

                # ── 藍色區：狀態內容 ──
                if self._is_running:
                    # 執行中：動態進度點 + 狀態訊息
                    dots = "." * ((time.ticks_ms() // 500) % 4)
                    dm.draw_text_centered(f"Running{dots}", 22)
                    # 訊息截斷（最多 16 字對應 128px）
                    msg = self._status_msg[:16]
                    dm.draw_text_centered(msg, 36)
                    dm.draw_text_centered("[R] Cancel", 54)
                else:
                    # 閒置：狀態訊息 + 啟動提示
                    msg = self._status_msg[:16]
                    dm.draw_text_centered(msg, 26)
                    dm.draw_text_centered("[R] Start", 46)

                dm.commit()
            await asyncio.sleep_ms(300)

    def handle_input(self, button_id: int, is_long_press: bool = False) -> None:
        """處理按鍵事件

        Args:
            button_id (int): 按鍵 ID（16=Left, 17=Right）。
            is_long_press (bool): 是否為長按。
        """
        # 短按 Right（Pin 17）：啟動或取消配對流程
        if button_id == 17 and not is_long_press:
            if not self._is_running:
                if self._is_already_registered():
                    self._status_msg = "Already registered"
                    return
                self._is_running = True
                self._status_msg = "Starting..."
                self._register_task = asyncio.create_task(self._register_flow())
            else:
                # 再次按下取消
                if self._register_task and not self._register_task.done():
                    self._register_task.cancel()
                self._is_running = False
                self._status_msg = "Cancelled"
