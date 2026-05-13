import time

import tm1637
import uasyncio as asyncio
from machine import PWM, Pin


class RGBLed:
    """提供 RGB LED 的硬體控制介面。"""

    def __init__(self, pins=(25, 26, 27), freq=1000) -> None:
        """初始化 PWM 引腳並設定頻率。"""
        self.pin_r = PWM(Pin(pins[0]))
        self.pin_g = PWM(Pin(pins[1]))
        self.pin_b = PWM(Pin(pins[2]))

        self.pin_r.freq(freq)
        self.pin_g.freq(freq)
        self.pin_b.freq(freq)
        self.set_color(0, 0, 0)

    def set_color(self, r: int, g: int, b: int) -> None:
        """設定 RGB LED 顏色。"""
        duty_r = int((r / 255) * 65535)
        duty_g = int((g / 255) * 65535)
        duty_b = int((b / 255) * 65535)

        self.pin_r.duty_u16(duty_r)
        self.pin_g.duty_u16(duty_g)
        self.pin_b.duty_u16(duty_b)

    def deinit(self) -> None:
        """釋放 PWM 硬體資源。"""
        self.pin_r.deinit()
        self.pin_g.deinit()
        self.pin_b.deinit()


class Display:
    """提供 TM1637 七段顯示器的硬體控制介面。"""
    
    def __init__(self, pins=(13, 4), brightness: int = 3) -> None:
        self.device = tm1637.TM1637(clk=Pin(pins[0]), dio=Pin(pins[1]))
        self.device.brightness(brightness)

    def show(self, text: str) -> None:
        self.device.show(text)

    def number(self, num: int) -> None:
        self.device.number(num)

    def numbers(self, num1: int, num2: int, colon: bool = True) -> None:
        self.device.numbers(num1, num2, colon)

    def scroll(self, text: str, delay: int = 250) -> None:
        self.device.scroll(text, delay)

    def clear(self) -> None:
        self.device.write([0, 0, 0, 0])

    def temperature(self, temp: int) -> None:
        self.device.temperature(temp)

    def deinit(self) -> None:
        self.device.write([0, 0, 0, 0])


class Buzzer:
    """提供蜂鳴器的非同步背景硬體控制介面。"""
    
    FREQS = {
        "0": 0,    # 休止符
        "1": 262,  # Do
        "2": 294,  # Re
        "3": 330,  # Mi
        "4": 349,  # Fa
        "5": 392,  # Sol
        "6": 440,  # La
        "7": 494,  # Si
    }

    def __init__(self, pin=14) -> None:
        self.pin_num = pin
        self.device = None
        self.pin = None  # 儲存 Pin 物件的強參照
        self._playing_task = None

    def _init_pwm(self):
        if self.device is None:
            # 必須宣告為變數存起來，否則匿名 Pin 會被 GC 回收，導致 deinit 時腳位失憶變成浮接狀態
            self.pin = Pin(self.pin_num, Pin.OUT)
            self.pin.value(0)
            self.device = PWM(self.pin)
            self.device.duty_u16(0)

    def _deinit_pwm(self):
        if self.device:
            try:
                self.device.duty_u16(0)
                self.device.deinit()
            except:
                pass
            self.device = None
        if self.pin:
            try:
                # 剛剛的推論被您點醒了：既然開機預設狀態是安靜的，
                # 我們播完後就該「徹底退回開機時的輸入狀態」，切斷所有輸出能力。
                self.pin.init(Pin.IN)
            except:
                pass

    def play(self, melody: str, beat_duration: float = 0.4) -> None:
        """播放簡譜 (非同步背景播放)"""
        self.stop()
        self._init_pwm()
        self._playing_task = asyncio.create_task(self._play_async(melody, beat_duration))

    def stop(self) -> None:
        """立即停止播放"""
        if self._playing_task:
            self._playing_task.cancel()
            self._playing_task = None
        self._deinit_pwm()

    async def _play_async(self, melody: str, beat_duration: float) -> None:
        try:
            for note in str(melody):
                freq = self.FREQS.get(note, 0)
                if freq > 0 and self.device:
                    self.device.freq(freq)
                    self.device.duty_u16(32768) # 50% 佔空比
                elif self.device:
                    self.device.duty_u16(0)
                
                # 90% 發聲, 10% 靜音區隔 (避免連音糊在一起)
                await asyncio.sleep(beat_duration * 0.9)
                if self.device:
                    self.device.duty_u16(0)
                await asyncio.sleep(beat_duration * 0.1)
        except asyncio.CancelledError:
            pass
        finally:
            self._deinit_pwm()

    def deinit(self) -> None:
        self.stop()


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
            # 初始化封裝好的 Display
            self.display = Display(pins=(13, 4))
        except Exception as e:
            print(f"[DeviceManager] Display init failed: {e}")
            self.display = None

        try:
            # 初始化封裝好的蜂鳴器 (預設引腳 14)
            self.buzzer = Buzzer(pin=14)
        except Exception as e:
            print(f"[DeviceManager] Buzzer init failed: {e}")
            self.buzzer = None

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

    def play_buzzer(self, melody: str, beat_duration: float = 0.4) -> bool:
        if self.buzzer:
            self.buzzer.play(melody, beat_duration)
            return True
        return False

    def stop_buzzer(self) -> bool:
        if self.buzzer:
            self.buzzer.stop()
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
                except Exception:
                    pass

            # 2. 關燈 (LED 預設行為)
            if self.owners.get("led") is None and self.led:
                if not self._led_idle_state:
                    self.led.set_color(0, 0, 0)
                    self._led_idle_state = True
            
            # 使用 200ms 的迴圈頻率更新
            await asyncio.sleep_ms(200)
