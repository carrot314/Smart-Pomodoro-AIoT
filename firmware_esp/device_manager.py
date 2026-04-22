import time
import uasyncio as asyncio
from common import RGBLed, Display

class DeviceManager:
    """硬體抽象層與資源調度器
    統一掌管各類外設（LED, TM1637 數字屏及未來的蜂鳴器）。
    利用權限接管 (claim/release) 制，確保外設不發生衝突，
    並於無人使用的空檔自動啟動背景行為（如顯示系統時鐘）。
    """
    def __init__(self):
        try:
            self.led = RGBLed(pins=(25, 26, 27))
        except Exception as e:
            print(f"[DeviceManager] LED init failed: {e}")
            self.led = None

        try:
            # 依賴 common 內封裝好的 Display
            self.display = Display(pins=(13, 4))
        except Exception as e:
            print(f"[DeviceManager] Display init failed: {e}")
            self.display = None

        self.owners = {
            "led": None,
            "display": None,
            "buzzer": None,
        }

        # 用於判斷狀態是否改變，避免不必要的 I2C/IO 刷屏
        self._last_sec = -1
        self._led_idle_state = False

        self._daemon_task = asyncio.create_task(self._daemon_loop())

    def claim(self, owner_name: str, resources: list) -> None:
        """申請接管特定資源"""
        for res in resources:
            if res in self.owners:
                self.owners[res] = owner_name
                # 當有人接管時，重置 idle state，以便未來釋放時會重新刷新預設畫面
                if res == "led":
                    self._led_idle_state = False

    def release(self, owner_name: str, resources: list) -> None:
        """釋放特定資源"""
        for res in resources:
            if self.owners.get(res) == owner_name:
                self.owners[res] = None

    def set_led(self, r: int, g: int, b: int, owner: str) -> bool:
        if self.owners.get("led") == owner and self.led:
            self.led.set_color(r, g, b)
            return True
        return False

    def display_numbers(self, num1: int, num2: int, colon: bool = True, owner: str = None) -> bool:
        if self.owners.get("display") == owner and self.display:
            try:
                self.display.numbers(num1, num2, colon=colon)
                return True
            except:
                pass
        return False

    def display_clear(self, owner: str = None) -> bool:
        if self.owners.get("display") == owner and self.display:
            try:
                self.display.clear()
                return True
            except:
                pass
        return False

    async def _daemon_loop(self):
        """背景守護行程：每秒檢查一次，將無人認領的資源退回初始設定"""
        while True:
            # 1. RTC 時鐘 (Display 預設行為)
            if self.owners.get("display") is None and self.display:
                try:
                    t = time.localtime()
                    h, m, s = t[3], t[4], t[5]
                    # 秒數改變時更新 colon 閃爍狀態
                    if s != self._last_sec:
                        self._last_sec = s
                        colon = (s % 2 == 0)
                        self.display.numbers(h, m, colon=colon)
                except Exception as e:
                    pass

            # 2. 關燈 (LED 預設行為)
            if self.owners.get("led") is None and self.led:
                if not self._led_idle_state:
                    self.led.set_color(0, 0, 0)
                    self._led_idle_state = True
            
            # 使用 200ms 的迴圈頻率更新
            await asyncio.sleep_ms(200)
