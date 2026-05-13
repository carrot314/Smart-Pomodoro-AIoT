import time

from machine import PWM, Pin

# 1. 初始化 PWM 腳位 (使用 GPIO 18)
buzzer_pin = Pin(18, Pin.OUT)
buzzer = PWM(buzzer_pin)


def play_tone(frequency, duration):
    """控制蜂鳴器發出指定頻率的聲音"""
    if frequency > 0:
        buzzer.freq(frequency)
        buzzer.duty_u16(32768)  # 設定 50% 占空比產生方波
    else:
        buzzer.duty_u16(0)  # 靜音

    time.sleep(duration)
    buzzer.duty_u16(0)  # 單個音符結束後靜音


# 2. 定義基礎音符頻率 (Hz)
notes = {"Do": 262, "Re": 294, "Mi": 330}

print("開始播放 Do-Re-Mi...")

# 3. 依序播放音符
play_tone(notes["Do"], 0.5)
time.sleep(0.1)  # 音符之間的短暫停頓，讓聲音更俐落
play_tone(notes["Re"], 0.5)
time.sleep(0.1)
play_tone(notes["Mi"], 0.5)

# 4. 釋放硬體資源 (好習慣)
buzzer.deinit()
print("播放結束！")
