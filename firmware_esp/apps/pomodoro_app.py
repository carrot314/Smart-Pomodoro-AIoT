import machine
import uasyncio as asyncio
import ujson
from base_app import BaseApp
from common import build_server_url
from display_manager import DisplayManager

from pomodoro import PomodoroSignal, PomodoroState, PomodoroTimer


class PomodoroApp(BaseApp):
    """番茄鐘應用程式

    針對 0.96吋雙色 OLED（128x64）重新設計畫面佈局：

    雙色分區對應：
    ┌────────────────────────────┐  row 0
    │ FOCUSING           2/4     │  黃色區 (row 0-15): 狀態 + 進度
    ├────────────────────────────┤  row 15
    │                            │
    │        25 : 00             │  藍色區 (row 16-63)
    │                            │  大字倒計時 (3x 縮放, y=22)
    │  ████████████░░░░░░░░░░░░  │  進度條 (y=54)
    └────────────────────────────┘  row 63
    """

    DEFAULT_CONFIG = {
        "learning_t": 25,
        "short_rest_t": 5,
        "long_rest_t": 15,
        "long_rest_interval": 2,
        "target_count": 4,
    }
    # DEFAULT_CONFIG = {
    #     "learning_t": 1,
    #     "short_rest_t": 1,
    #     "long_rest_t": 1,
    #     "long_rest_interval": 2,
    #     "target_count": 4,
    # }

    # 類別屬性：供選單在未實例化時讀取
    name = "Pomodoro"
    icon = bytearray(
        [
            0x00, 0x0F, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x1F, 0x00,
            0x00, 0x1E, 0x00, 0x07, 0xDE, 0xE0, 0x0F, 0xFF, 0xF0, 0x1F, 0xFF, 0xF8,
            0x3F, 0xFF, 0xFC, 0x7F, 0xFF, 0xFE, 0x7F, 0xFF, 0xFE, 0x7F, 0xFF, 0xFE,
            0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF,
            0x7F, 0xFF, 0xFE, 0x7F, 0xFF, 0xFE, 0x3F, 0xFF, 0xFC, 0x1F, 0xFF, 0xF8,
            0x0F, 0xFF, 0xF0, 0x07, 0xFF, 0xE0, 0x03, 0xFF, 0xC0, 0x00, 0x7E, 0x00,
        ]
    )
    icon_small = bytearray(
        [
            0x00, 0x00, 0x01, 0x80, 0x03, 0xC0, 0x03, 0xC0,
            0x1F, 0xF8, 0x3F, 0xFC, 0x7F, 0xFE, 0x7F, 0xFE,
            0x7F, 0xFE, 0x7F, 0xFE, 0x7F, 0xFE, 0x7F, 0xFE,
            0x3F, 0xFC, 0x1F, 0xF8, 0x07, 0xE0, 0x00, 0x00,
        ]
    )

    def __init__(self, manager):
        super().__init__(manager)
        # 使用同步版狀態機
        self.timer = PomodoroTimer(context=self.DEFAULT_CONFIG.copy())

    async def on_start(self) -> None:
        """進入前台時呼叫"""
        self.log("on_start called.")
        self.log("[POMO] Sync timer started/resumed.")

    async def on_loop(self) -> None:
        """前台主渲染循環

        佈局：
          - 黃色區 (0-15)  : 左=狀態文字, 右=回合進度
          - 藍色區 (16-53) : 3x 放大倒計時數字（置中）
          - 藍色區底部(54-63): 整體工作進度條
        """
        self.log("Foreground loop entered.")
        dm = DisplayManager(self.manager.display)
        prev_state = self.timer.state  # IDEA: 用於偵測狀態自然轉換（如自然結束）

        while True:
            # 1. 驅動狀態機 (步進時間)
            self.timer.update()

            # 2. 獲取渲染快照
            snap = self.timer.now()
            state = snap["state"]
            sub_state = snap.get("sub_state")
            rest_type = snap.get("rest_type")
            cd = int(snap.get("countdown", snap.get("learning_t", 25) * 60))
            current_round = snap.get("current_count", 1)
            target_round = snap.get("target_count", 4)

            # 3. 組合顯示字串
            if state == PomodoroState.WORK:
                if sub_state == PomodoroState.LEARNING:
                    title = "FOCUSING"
                else:
                    title = "L.REST" if rest_type == PomodoroState.LONG_REST else "S.REST"
            elif state == PomodoroState.PAUSE:
                title = "PAUSED"
            else:
                title = "IDLE"

            progress_str = f"{current_round}/{target_round}"

            # 4. 渲染
            dm.clear()

            # ── 黃色頂欄 (row 0-15)：狀態 + 回合進度 ──
            dm.draw_header(title, progress_str)

            # ── 藍色區 (row 16-63)：大字倒計時 ──
            mins, secs = divmod(cd, 60)
            time_str = f"{mins:02d}:{secs:02d}"
            # 3x 縮放: 5字元 * 8px * 3 = 120px，水平置中
            # 垂直置中於藍色區 48px 上半段 (y=16+5=21 讓視覺置中)
            dm.draw_scaled_text_centered(time_str, 22, scale=3)

            # ── 藍色區底部 (y=54-63)：當前階段時間進度條 ──
            # FIX: 原邏輯 (current_round - 1) / target_round 在 round 1 永遠為 0。
            # 改為顯示當前階段（專注/休息）的時間消耗進度：
            #   progress = (total_segment - countdown) / total_segment
            # 頂欄已有 "1/4" 回合計數，進度條負責即時的「當下進度」視覺化。
            if state == PomodoroState.IDLE:
                dm.draw_text_centered("Press SELECT", 55)
            else:
                # 根據當前子狀態取對應的總時長（秒）
                if sub_state == PomodoroState.LEARNING:
                    total_seg = snap.get("learning_t", 25) * 60
                elif rest_type == PomodoroState.LONG_REST:
                    total_seg = snap.get("long_rest_t", 15) * 60
                else:
                    total_seg = snap.get("short_rest_t", 5) * 60

                # 已流逝 = 總時長 - 剩餘倒計時；轉換為 0.0~1.0 進度
                elapsed = max(0, total_seg - cd)
                # 正常線性進度條
                # progress = elapsed / total_seg if total_seg > 0 else 0.0
                t = elapsed / total_seg if total_seg > 0 else 0.0
                
                # 客製化平滑曲線 (Cubic Polynomial)
                # 完美貼合：t=0.2 時約為 0.3，t=0.5 時為 0.55
                progress = t * (1.91 - 2.33 * t + 1.42 * (t ** 2))
                # 確保數值界於 0.0 到 1.0 之間 (防禦性編程)
                progress = min(1.0, max(0.0, progress))
                
                dm.draw_progress_bar(4, 55, 120, 7, progress)

            dm.commit()

            # 偵測番茄鐘自然結束（進入 IDLE）
            if prev_state != PomodoroState.IDLE and state == PomodoroState.IDLE:
                self._notify_pomo_state("stop")
                asyncio.create_task(self._upload_record())

            prev_state = state
            await asyncio.sleep_ms(500)


    def handle_input(self, button_id: int, is_long_press: bool = False) -> None:
        """處理按鍵事件

        Args:
            button_id (int): 按鍵 ID（16=Left, 17=Right）
            is_long_press (bool): 是否為長按
        """
        if is_long_press:
            if button_id == 17:
                self.log("Resetting Pomodoro timer.")
                # 如果從運行中重置，需要通知後端停止 AI
                if self.timer.state != PomodoroState.IDLE:
                    self._notify_pomo_state("stop")
                self.timer = PomodoroTimer(context=self.DEFAULT_CONFIG.copy())
            return

        self.log(f"Input received: Pin {button_id}")

        if button_id == 17:  # Right 短按: 切換 暫停/開始
            if self.timer.state == PomodoroState.PAUSE:
                self.log("Resuming session.")
                self.timer.update(signal=PomodoroSignal.START, msg="用戶繼續番茄鐘")
            elif self.timer.state == PomodoroState.WORK:
                self.log("Pausing session.")
                self.timer.update(signal=PomodoroSignal.INTERRUPT, msg="用戶主動暫停")
            elif self.timer.state == PomodoroState.IDLE:
                self.timer.start()
                self._notify_pomo_state("start")  # 從硬體啟動番茄鐘，通知後端啟用 AI

        elif button_id == 17:  # Next: 跳過當前階段
            if self.timer.state == PomodoroState.WORK:
                snap = self.timer.now()
                if snap.get("sub_state") == PomodoroState.REST:
                    self.log("Skipping to next phase.")
                    self.timer.update(signal=PomodoroSignal.NEXT)

    def _notify_pomo_state(self, action: str) -> None:
        """透過 WsApp 向後端上報番茄鐘的啟動/結束狀態。

        此方法為 fire-and-forget，WS 未連線時靜默忽略，
        不影響 ESP32 本地的計時器運行。

        Args:
            action (str): 狀態動作，"start" 或 "stop"。
        """
        ws_app = self.manager.get_app("wsapp")
        if ws_app:
            ws_app.send_upstream({"type": "pomo_state", "action": action})
            self.log(f"pomo_state '{action}' sent upstream.")
        else:
            self.log("_notify_pomo_state: WsApp not found, skipping.")

    def handle_ws_event(self, data: dict) -> None:
        """處理來自遠端的番茄鐘控制指令。

        透過 WsApp 路由分發，接收 type 為 "pomo_cmd" 的指令。
        指令來源可為 AI 偵測、網頁端遠端操作或系統排程等。

        支援的 action：
          - "pause": 暫停計時（僅在 WORK 狀態下生效）
          - "resume": 恢復計時（僅在 PAUSE 狀態下生效）

        Args:
            data (dict): 完整的指令資料，
                預期格式: {"type": "pomo_cmd", "action": "pause"|"resume", "reason": "..."}
        """
        action = data.get("action")
        reason = data.get("reason", "Remote Command")

        if action == "pause" and self.timer.state == PomodoroState.WORK:
            self.log(f"Remote PAUSE: {reason}")
            self.timer.update(signal=PomodoroSignal.INTERRUPT, msg=reason)

        elif action == "resume" and self.timer.state == PomodoroState.PAUSE:
            self.log(f"Remote RESUME: {reason}")
            self.timer.update(signal=PomodoroSignal.START, msg=reason)

    # ── 資料上傳 ──

    # NOTE: 上傳時需過濾掉的只用於本地渲染的即時欄位
    _UPLOAD_EXCLUDE_KEYS = {
        "trigger_time", "countdown", "rest_type",
        "state", "sub_state",
    }

    async def _upload_record(self) -> None:
        """將已完成的番茄鐘記錄上傳至後端 API。

        從 config.json 讀取伺服器位址與設備 Key，
        將 timer.now() 的快照過濾後，附上 device ID 與 is_completed 欄位，
        透過 HTTP POST 送至 /pomodoros/device-upload/。

        此方法為 fire-and-forget，失敗時僅記錄日誌，不影響本地運作。
        """
        import urequests
        from common import get_server_config

        try:
            with open("config.json") as f:
                config = ujson.load(f)

            key = config["info"].get("key", "")
            chip_id = machine.unique_id().hex()
            
            host, _ = get_server_config()

            if not host or not key:
                self.log("_upload_record: Missing server IP or Key, skip.")
                return

            # 組裝上傳資料：timer.now() 去掉即時欄位，加上 device 與 is_completed
            snap = self.timer.now()
            payload = {
                k: v for k, v in snap.items()
                if k not in self._UPLOAD_EXCLUDE_KEYS
            }
            payload["device"] = chip_id
            payload["is_completed"] = True

            url = build_server_url("http", "/pomodoros/device-upload/")
            headers = {
                "Content-Type": "application/json",
                "X-Device-ID": chip_id,
                "X-Device-Key": key,
            }

            self.log(f"Uploading record to {url}:{payload}")
            resp = urequests.post(url, data=ujson.dumps(payload), headers=headers)
            self.log(f"Upload response: {resp.status_code}")
            if resp.status_code not in (200, 201):
                self.log(f"Upload response text: {resp.text}")
            resp.close()

        except Exception as e:
            self.log(f"_upload_record error: {e}")
