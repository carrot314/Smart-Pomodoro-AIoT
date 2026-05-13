import time

from machine import PWM, Pin

# 根據你的腳位設定：B=27, G=26, R=25
# 初始化 PWM 引腳
pin_b = PWM(Pin(27))
pin_g = PWM(Pin(26))
pin_r = PWM(Pin(25))

# 設定 PWM 頻率 (1000Hz 是控制 LED 很平滑的標準頻率)
pin_b.freq(1000)
pin_g.freq(1000)
pin_r.freq(1000)

# 建立調色函式 (輸入 r, g, b 範圍皆為 0~255)
def set_color(r, g, b):
    # 將 0~255 的數值，按比例映射到 MicroPython 需要的 0~65535
    duty_r = int((r / 255) * 65535)
    duty_g = int((g / 255) * 65535)
    duty_b = int((b / 255) * 65535)
    
    # 輸出 PWM 訊號
    pin_r.duty_u16(duty_r)
    pin_g.duty_u16(duty_g)
    pin_b.duty_u16(duty_b)

try:
    print("開始測試 RGB 顏色...")
    while True:
        print("測試: 紅色 (Red)")
        set_color(255, 0, 0)
        time.sleep(1)

        print("測試: 綠色 (Green)")
        set_color(0, 255, 0)
        time.sleep(1)

        print("測試: 藍色 (Blue)")
        set_color(0, 0, 255)
        time.sleep(1)

        print("測試: 黃色 (Red + Green)")
        set_color(255, 255, 0)
        time.sleep(1)

        print("測試: 青色 (Green + Blue)")
        set_color(0, 255, 255)
        time.sleep(1)

        print("測試: 紫色 (Red + Blue)")
        set_color(255, 0, 255)
        time.sleep(1)

        print("測試: 白色 (全亮)")
        set_color(255, 255, 255)
        time.sleep(1)

        print("測試: 關閉 (全滅)")
        set_color(0, 0, 0)
        time.sleep(1)

except KeyboardInterrupt:
    # 當你在終端機按下 Ctrl+C 停止程式時，安全關閉所有燈光
    set_color(0, 0, 0)
    print("程式已結束，燈光已關閉。")