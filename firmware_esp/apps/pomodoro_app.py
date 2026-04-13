import uasyncio as asyncio
from libs.base_app import BaseApp

from pomodoro import PomodoroSignal, PomodoroState, PomodoroTimer


class PomodoroApp(BaseApp):
    # 配置常量
    DEFAULT_CONFIG = {
        "learning_t": 25,
        "short_rest_t": 5,
        "long_rest_t": 15,
        "long_rest_interval": 2,
        "target_count": 4,
    }

    def __init__(self, manager):
        super().__init__(manager)
        self.name = "Pomodoro"
        # 使用更穩定的同步版狀態機
        self.timer = PomodoroTimer(context=self.DEFAULT_CONFIG.copy())

        # 圖標 (番茄)
        self.icon = bytearray(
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
                0x00,
                0x00,
                0x00,
                0x00,
            ]
        )

    async def on_start(self):
        self.log("on_start called.")
        if self.timer.state == PomodoroState.IDLE:
            self.log("Starting a new Pomodoro session.")
            self.timer.start()
        self.log("[POMO] Sync timer started/resumed.")

    async def on_loop(self):
        self.log("Foreground loop entered.")
        display = self.manager.display
        while True:
            # 1. 驅動狀態機 (步進時間)
            self.timer.update()

            # 2. 獲取渲染快照
            snap = self.timer.now()
            state = snap["state"]
            sub_state = snap.get("sub_state")
            rest_type = snap.get("rest_type")
            cd = int(snap["countdown"])
            current_round = snap["current_count"]
            target_round = snap["target_count"]

            # 3. 渲染 UI
            display.fill(0)

            title = "IDLE"
            if state == PomodoroState.WORK:
                if sub_state == PomodoroState.LEARNING:
                    title = "FOCUSING"
                else:
                    title = (
                        "L.REST" if rest_type == PomodoroState.LONG_REST else "S.REST"
                    )
            elif state == PomodoroState.PAUSE:
                title = "PAUSED"

            display.text(title, (128 - len(title) * 8) // 2, 15, 1)
            mins, secs = divmod(cd, 60)
            display.text(f"{mins:02d}:{secs:02d}", 44, 35, 1)
            progress_str = f"Rnd {current_round}/{target_round}"
            display.text(progress_str, (128 - len(progress_str) * 8) // 2, 52, 1)

            display.show()
            await asyncio.sleep_ms(500)

    def handle_input(self, button_id, is_long_press=False):
        if is_long_press:
            return
        self.log(f"Input received: Pin {button_id}")

        if button_id == 4:  # Select: 切換 暫停/開始
            if self.timer.state == PomodoroState.PAUSE:
                self.log("Resuming session.")
                self.timer.update(signal=PomodoroSignal.START,msg="用戶繼續番茄鐘")
            elif self.timer.state == PomodoroState.WORK:
                self.log("Pausing session.")
                self.timer.update(signal=PomodoroSignal.INTERRUPT,msg="用戶主動暫停")
            elif self.timer.state == PomodoroState.IDLE:
                self.timer.start()

        elif button_id == 13:  # Next: 跳過當前階段
            if self.timer.state == PomodoroState.WORK:
                self.log("Skipping to next phase.")
                self.timer.update(signal=PomodoroSignal.NEXT)
