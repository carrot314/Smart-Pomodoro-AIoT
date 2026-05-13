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
        "buzzer_start": "135",
        "buzzer_finish": "13556531",
        "buzzer_rest": "53",
        "buzzer_work": "35",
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
            0x00,
            0x0F,
            0x00,
            0x00,
            0x1F,
            0x00,
            0x00,
            0x1F,
            0x00,
            0x00,
            0x1F,
            0x00,
            0x00,
            0x1E,
            0x00,
            0x07,
            0xDE,
            0xE0,
            0x0F,
            0xFF,
            0xF0,
            0x1F,
            0xFF,
            0xF8,
            0x3F,
            0xFF,
            0xFC,
            0x7F,
            0xFF,
            0xFE,
            0x7F,
            0xFF,
            0xFE,
            0x7F,
            0xFF,
            0xFE,
            0xFF,
            0xFF,
            0xFF,
            0xFF,
            0xFF,
            0xFF,
            0xFF,
            0xFF,
            0xFF,
            0xFF,
            0xFF,
            0xFF,
            0x7F,
            0xFF,
            0xFE,
            0x7F,
            0xFF,
            0xFE,
            0x3F,
            0xFF,
            0xFC,
            0x1F,
            0xFF,
            0xF8,
            0x0F,
            0xFF,
            0xF0,
            0x07,
            0xFF,
            0xE0,
            0x03,
            0xFF,
            0xC0,
            0x00,
            0x7E,
            0x00,
        ]
    )
    icon_small = bytearray(
        [
            0x00,
            0x00,
            0x01,
            0x80,
            0x03,
            0xC0,
            0x03,
            0xC0,
            0x1F,
            0xF8,
            0x3F,
            0xFC,
            0x7F,
            0xFE,
            0x7F,
            0xFE,
            0x7F,
            0xFE,
            0x7F,
            0xFE,
            0x7F,
            0xFE,
            0x7F,
            0xFE,
            0x3F,
            0xFC,
            0x1F,
            0xF8,
            0x07,
            0xE0,
            0x00,
            0x00,
        ]
    )

    def __init__(self, manager):
        super().__init__(manager)
        # 使用同步版狀態機
        self.timer = PomodoroTimer(context=self._get_config_context())
        self._visual_state = None
        self._led_anim_task = None

    def _get_config_context(self) -> dict:
        """從 config.json 讀取計時器參數，若失敗則回退預設值。"""
        context = self.DEFAULT_CONFIG.copy()
        try:
            with open("config.json") as f:
                cfg = ujson.load(f)
            pomo_cfg = cfg.get("pomodoro", {})
            for k in context.keys():
                if k in pomo_cfg:
                    context[k] = pomo_cfg[k]
        except:
            pass
        return context

    async def on_start(self) -> None:
        """進入前台時呼叫"""
        self.log("on_start called.")
        self.log("[POMO] Sync timer started/resumed.")

        if hasattr(self.manager, "device") and self.manager.device:
            self.manager.device.claim("pomodoro", ["led", "display"])

        self._visual_state = None  # Reset visual state detection

        asyncio.create_task(self._flush_queue_bg())

    async def on_stop(self) -> None:
        """退出前台時呼叫"""
        self._cancel_anim()

        if hasattr(self.manager, "device") and self.manager.device:
            self.manager.device.release("pomodoro", ["led", "display"])

        self.log("on_stop called.")

    def _cancel_anim(self) -> None:
        if hasattr(self, "_led_anim_task") and self._led_anim_task:
            self._led_anim_task.cancel()
            self._led_anim_task = None

    async def _flash_task(self, r: int, g: int, b: int) -> None:
        try:
            # 閃爍 2 次
            for _ in range(2):
                if hasattr(self.manager, "device") and self.manager.device:
                    self.manager.device.set_led(r, g, b, owner="pomodoro")
                await asyncio.sleep_ms(150)
                if hasattr(self.manager, "device") and self.manager.device:
                    self.manager.device.set_led(0, 0, 0, owner="pomodoro")
                await asyncio.sleep_ms(150)
            # 最後固定顏色
            if hasattr(self.manager, "device") and self.manager.device:
                self.manager.device.set_led(r, g, b, owner="pomodoro")
        except asyncio.CancelledError:
            pass

    async def _breathe_task(self, r: int, g: int, b: int) -> None:
        import math

        try:
            # 進入呼吸前始終先閃爍 2 次作為提示
            for _ in range(2):
                if hasattr(self.manager, "device") and self.manager.device:
                    self.manager.device.set_led(r, g, b, owner="pomodoro")
                await asyncio.sleep_ms(150)
                if hasattr(self.manager, "device") and self.manager.device:
                    self.manager.device.set_led(0, 0, 0, owner="pomodoro")
                await asyncio.sleep_ms(150)

            steps = 100
            delay_ms = 40  # 一個完整週期: 100 * 40ms = 4秒鐘
            while True:
                for i in range(steps):
                    if not (hasattr(self.manager, "device") and self.manager.device):
                        return
                    # Sine curve smoothing (0 -> pi) squared for perfect eye perception
                    base_ratio = math.sin((i / steps) * math.pi) ** 2

                    # 讓最暗的時候保持 10% 的亮度，不要完全熄滅
                    min_ratio = 0.1
                    ratio = min_ratio + (1.0 - min_ratio) * base_ratio

                    curr_r = int(r * ratio)
                    curr_g = int(g * ratio)
                    curr_b = int(b * ratio)

                    self.manager.device.set_led(
                        curr_r, curr_g, curr_b, owner="pomodoro"
                    )
                    await asyncio.sleep_ms(delay_ms)
        except asyncio.CancelledError:
            pass

    def _trigger_led_by_state(self, visual_state: str) -> None:
        self._cancel_anim()

        color_map = {
            "LEARNING": (255, 50, 0),
            "SHORT_REST": (0, 255, 50),
            "LONG_REST": (0, 50, 255),
            "PAUSED": (255, 0, 0),  # 微弱橘黃警戒
            "IDLE": (30, 30, 30),  # 微弱白光待機
        }
        color = color_map.get(visual_state, (0, 0, 0))

        if visual_state == "LONG_REST":
            # 長休息: 閃爍後呼吸
            self._led_anim_task = asyncio.create_task(self._breathe_task(*color))
        elif visual_state in ("LEARNING", "SHORT_REST"):
            # 工作或短休息: 閃爍後常亮
            self._led_anim_task = asyncio.create_task(self._flash_task(*color))
        else:
            # 待機或暫停：直接切入靜態常亮，沒有動畫
            if hasattr(self.manager, "device") and self.manager.device:
                self.manager.device.set_led(*color, owner="pomodoro")

    async def _flush_queue_bg(self) -> None:
        import network

        if not network.WLAN(network.STA_IF).isconnected():
            return
        # NOTE: 等待 UI 渲染並讓 WS 連線穩定後再上傳
        await asyncio.sleep(3)
        await self.flush_queue()

    async def on_loop(self) -> None:
        """前台主渲染循環

        佈局：
          - 黃色區 (0-15)  : 左=狀態文字, 右=回合進度
          - 藍色區 (16-53) : 3x 放大倒計時數字（置中）
          - 藍色區底部(54-63): 整體工作進度條
        """
        self.log("Foreground loop entered.")
        dm = DisplayManager(self.manager.display)
        prev_state = self.timer.state
        # NOTE: 用於偵測狀態自然轉換（如自然結束）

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

            # 3. 組合顯示字串與 LED 狀態
            if state == PomodoroState.WORK:
                if sub_state == PomodoroState.LEARNING:
                    title = "FOCUSING"
                    v_state = "LEARNING"
                else:
                    title = (
                        "L.REST" if rest_type == PomodoroState.LONG_REST else "S.REST"
                    )
                    v_state = (
                        "LONG_REST"
                        if rest_type == PomodoroState.LONG_REST
                        else "SHORT_REST"
                    )
            elif state == PomodoroState.PAUSE:
                title = "PAUSED"
                v_state = "PAUSED"
            else:
                title = "IDLE"
                v_state = "IDLE"

            progress_str = f"{current_round}/{target_round}"

            # 控制 LED 切換與特效
            if self._visual_state != v_state:
                prev_v_state = self._visual_state
                self._visual_state = v_state
                self._trigger_led_by_state(v_state)

                # —— 觸發狀態轉換對應的蜂鳴器 ——
                if hasattr(self.manager, "device") and self.manager.device:
                    ctx = self.timer.context
                    # 當前進入 LEARNING
                    if v_state == "LEARNING":
                        if prev_v_state in ("SHORT_REST", "LONG_REST"):
                            # 從休息進入學習
                            self.manager.device.play_buzzer(ctx.get("buzzer_work", "35"), beat_duration=0.2)
                        elif prev_v_state is None or prev_v_state == "IDLE":
                            # 第一次從 IDLE 開始番茄鐘流程
                            self.manager.device.play_buzzer(ctx.get("buzzer_start", "135"), beat_duration=0.2)
                    
                    # 當前進入 SHORT_REST 或 LONG_REST
                    elif v_state in ("SHORT_REST", "LONG_REST") and prev_v_state == "LEARNING":
                        # 進入休息
                        if v_state == "SHORT_REST":
                            self.manager.device.play_buzzer(ctx.get("buzzer_short_rest", "53"), beat_duration=0.2)
                        else:
                            self.manager.device.play_buzzer(ctx.get("buzzer_long_rest", "5353"), beat_duration=0.2)

            # 4. 渲染
            dm.clear()

            # ── 黃色頂欄 (row 0-15)：狀態 + 回合進度 ──
            dm.draw_header(title, progress_str)

            # ── 藍色區 (row 16-63)：大字倒計時 ──
            mins, secs = divmod(cd, 60)
            time_str = f"{mins:02d}:{secs:02d}"

            if hasattr(self.manager, "device") and self.manager.device:
                self.manager.device.display_numbers(
                    mins, secs, colon=True, owner="pomodoro"
                )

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
                progress = t * (1.91 - 2.33 * t + 1.42 * (t**2))
                # 確保數值界於 0.0 到 1.0 之間 (防禦性編程)
                progress = min(1.0, max(0.0, progress))

                dm.draw_progress_bar(4, 55, 120, 7, progress)

            dm.commit()

            # 偵測番茄鐘自然結束（進入 IDLE）或手動取消重置
            if prev_state != PomodoroState.IDLE and state == PomodoroState.IDLE:
                self._notify_pomo_state("stop")
                if hasattr(self.manager, "device") and self.manager.device:
                    ctx = self.timer.context
                    self.manager.device.play_buzzer(ctx.get("buzzer_finish", "13556531"), beat_duration=0.2)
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
                self.timer = PomodoroTimer(context=self._get_config_context())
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

        elif button_id == 16:  # Next: 跳過當前階段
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
        "trigger_time",
        "countdown",
        "rest_type",
        "state",
        "sub_state",
    }

    async def _upload_record(self) -> None:
        """將已完成的番茄鐘記錄上傳至後端 API。
        失敗則存入本地 JSON 佇列。

        NOTE: urequests.post() 是阻塞式同步呼叫，會佔用 lwIP TCP socket。
        ESP32 lwIP 最多只能同時開 4~5 個 socket，若 WS socket 仍開著
        會導致 socket pool 競爭，進而引發 OSError -203（ECONNRESET）。
        因此必須在發起 HTTP 請求前，先主動關閉 WS 連線，讓 socket 資源
        空出來。WsApp 有自動重連機制，上傳完成後會在下個心跳週期自動重連。
        """
        import urequests
        from common import get_server_config

        snap = self.timer.now()
        payload = {k: v for k, v in snap.items() if k not in self._UPLOAD_EXCLUDE_KEYS}
        chip_id = machine.unique_id().hex()
        payload["device"] = chip_id
        payload["is_completed"] = True

        try:
            with open("config.json") as f:
                config = ujson.load(f)

            key = config["info"].get("key", "")
            host, _ = get_server_config()

            if not host or not key:
                self.log("_upload_record: Missing server IP or Key, save to queue.")
                self._save_to_queue(payload)
                return

            url = build_server_url("http", "/pomodoros/device-upload/")
            headers = {
                "Content-Type": "application/json",
                "X-Device-ID": chip_id,
                "X-Device-Key": key,
            }

            # HACK: 上傳前主動關閉 WS 連線，釋放 lwIP socket 資源
            # 避免 urequests 阻塞期間 WS 心跳失敗，導致 socket pool 耗盡
            ws_app = self.manager.get_app("wsapp")
            if ws_app and ws_app.is_connected:
                self.log("_upload_record: closing WS temporarily for HTTP upload.")
                ws_app.is_connected = False
                try:
                    await ws_app.ws_client.close()
                except Exception:
                    pass
                await asyncio.sleep_ms(200)  # 讓 close frame 發出去

            self.log(f"Uploading record to {url}")
            resp = urequests.post(
                url, data=ujson.dumps(payload), headers=headers, timeout=5
            )
            status = resp.status_code
            self.log(f"Upload response: {status}")
            if status not in (200, 201):
                self.log(f"Upload response text: {resp.text}")
                self._save_to_queue(payload)
            resp.close()

        except Exception as e:
            self.log(f"_upload_record error: {e}")
            self._save_to_queue(payload)

    def _save_to_queue(self, payload: dict) -> None:
        queue_file = "pomo_queue.json"
        try:
            with open("config.json") as f:
                cfg = ujson.load(f)
            max_size = cfg.get("pomodoro", {}).get("max_offline_records", 30)
        except:
            max_size = 30

        queue = []
        try:
            with open(queue_file) as f:
                queue = ujson.load(f)
        except:
            pass

        queue.append(payload)
        if len(queue) > max_size:
            queue = queue[-max_size:]

        try:
            with open(queue_file, "w") as f:
                ujson.dump(queue, f)
            self.log(f"Saved to queue. Total pending: {len(queue)}")
        except Exception as e:
            self.log(f"Failed to write queue: {e}")

    async def flush_queue(self, dm=None) -> int:
        """嘗試上傳所有積壓的紀錄。"""
        import network
        import urequests
        from common import get_server_config

        if not network.WLAN(network.STA_IF).isconnected():
            return 0

        queue_file = "pomo_queue.json"
        try:
            with open(queue_file) as f:
                queue = ujson.load(f)
        except:
            return 0

        if not queue:
            return 0

        try:
            with open("config.json") as f:
                config = ujson.load(f)
            key = config["info"].get("key", "")
            host, _ = get_server_config()
            if not host or not key:
                return 0
        except:
            return 0

        url = build_server_url("http", "/pomodoros/device-upload/")
        headers = {
            "Content-Type": "application/json",
            "X-Device-ID": machine.unique_id().hex(),
            "X-Device-Key": key,
        }

        success_count = 0
        remaining = []

        for i, record in enumerate(queue):
            if dm:
                dm.clear()
                dm.draw_header_centered("Cloud Sync")
                dm.draw_text_centered(f"Uploading {i+1}/{len(queue)}", 36)
                dm.commit()

            try:
                resp = urequests.post(
                    url, data=ujson.dumps(record), headers=headers, timeout=5
                )
                status = resp.status_code
                resp.close()
                if status in (200, 201):
                    success_count += 1
                else:
                    self.log(f"Flush failed at record {i+1}, status {status}")
                    remaining.append(record)
                    remaining.extend(queue[i + 1 :])
                    break
            except Exception as e:
                self.log(f"Flush exception at record {i+1}: {e}")
                remaining.append(record)
                remaining.extend(queue[i + 1 :])
                break

        if success_count > 0 or not remaining:
            try:
                with open(queue_file, "w") as f:
                    ujson.dump(remaining, f)
            except:
                pass

        return success_count
