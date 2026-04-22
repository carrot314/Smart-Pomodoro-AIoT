import time

from machine import PWM, Pin


def play_jianpu(melody, pin=14, beat_duration=0.4):
    """
    讀取數字簡譜並用無源蜂鳴器播放

    :param melody: 字串格式的簡譜，例如 "11556650"
    :param pin: 蜂鳴器正極連接的腳位 (預設為 14)
    :param beat_duration: 每個節拍的長度(秒)，預設 0.4 秒
    """

    # 建立簡譜數字與頻率 (Hz) 的對應表 (這裡設定為中音頻段)
    freqs = {
        "0": 0,  # 休止符 (靜音)
        "1": 262,  # Do
        "2": 294,  # Re
        "3": 330,  # Mi
        "4": 349,  # Fa
        "5": 392,  # Sol
        "6": 440,  # La
        "7": 494,  # Si
    }

    # 初始化 PWM
    buzzer_pin = Pin(pin, Pin.OUT)
    buzzer = PWM(buzzer_pin)

    print(f"開始播放簡譜: {melody}")

    try:
        # 逐字讀取簡譜字串
        for note in str(melody):
            if note in freqs:
                freq = freqs[note]

                # 發聲處理
                if freq > 0:
                    buzzer.freq(freq)
                    buzzer.duty_u16(32768)  # 50% 占空比發出聲音
                else:
                    buzzer.duty_u16(0)  # 頻率為 0 時設為靜音

                # 將一個節拍拆成兩段：90% 發聲，10% 靜音斷開
                # 這樣連續兩個相同的音 (例如 11) 才會聽得出是兩聲
                time.sleep(beat_duration * 0.9)
                buzzer.duty_u16(0)
                time.sleep(beat_duration * 0.1)

            else:
                # 如果字串裡包含空格或其他不認識的字元，就當作休止符延長時間
                buzzer.duty_u16(0)
                time.sleep(beat_duration)

    finally:
        # 確保程式結束或被中斷時，安全釋放硬體資源並靜音
        buzzer.duty_u16(0)
        buzzer.deinit()
        print("播放結束！")


# ==========================================
# 測試區塊
# ==========================================

# 測試 1：音階測試
star_song = "123456707654321"
play_jianpu(star_song)

time.sleep(1)  # 兩首歌之間休息一秒

# 測試 2：預設使用腳位 14，播放小星星 (0代表休止或延長音)
star_song = "1155665044332210"
play_jianpu(star_song)

time.sleep(1)  # 兩首歌之間休息一秒

# 測試 2：更改節奏速度，並指定其他腳位 (假設你的蜂鳴器接在腳位 18)
# 兩隻老虎
tiger_song = "1231123134503450"
play_jianpu(tiger_song, pin=18, beat_duration=0.3)
play_jianpu(tiger_song, pin=19, beat_duration=0.3)
play_jianpu(tiger_song, pin=32, beat_duration=0.3)
