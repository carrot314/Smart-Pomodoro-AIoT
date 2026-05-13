from time import sleep

import tm1637
from machine import Pin

# ==========================================
# 1. 硬體初始化與配置
# ==========================================
# CLK: 時鐘線, DIO: 數據線 (請確保引腳編號與實際接線一致)
# TM1637 是一種非標準 I2C 協定，因此不需要設定頻率
device = tm1637.TM1637(clk=Pin(22), dio=Pin(23))

def tm1637_comprehensive_demo():
    """
    TM1637 模組方法全覽：
    - brightness(0-7): 調整顯示亮度 (PWM控制)
    - number(int): 顯示整數 (-999 到 9999)
    - numbers(h, m, colon): 顯示時間格式，附帶冒號開關
    - show(str): 顯示 4 字元字串 (受限於 7 段碼外型)
    - hex(val): 以 16 進位顯示 (常用於 Debug)
    - temperature(n): 顯示數值並加上 *C 單位
    - scroll(str, delay): 跑馬燈捲動顯示文字
    - write(list): 底層控制，傳入列表定義每個 Segment 的亮滅
    """
    
    # --- A. 亮度測試 ---
    # 設定亮度 (3 為適中)，避免在 USB 供電下過亮造成雜訊
    device.brightness(3)
    
    # --- B. 數值與進位顯示 ---
    # 顯示 10 進位正整數
    device.number(1234)
    sleep(1)
    
    # 顯示 16 進位數值 (例如顯示 0xBEEF)
    device.hex(0xbeef)
    sleep(1)
    
    # --- C. 時間與特殊單位 ---
    # 顯示 12:59 (包含中間冒號)
    # 註：某些 TM1637 模組的冒號是硬體連動的，有些則可透過參數控制
    device.numbers(12, 59, colon=True)
    sleep(1)
    
    # 顯示溫度 (內建轉換邏輯，自動在末尾加上 *C)
    device.temperature(25)
    sleep(1)
    
    # --- D. 文字與跑馬燈 ---
    # 靜態顯示 (適合顯示 Cool, PLAY, Open, Fail 等)
    device.show("Cool")
    sleep(1)
    
    # 動態捲動 (當文字超過 4 個字元時非常實用)
    device.scroll("Hello MicroPython", delay=250)
    
    # --- E. 底層段碼控制 (The Hard Way) ---
    # 每一位元由一個 Byte 控制，bit 0-6 分別代表 a-g 段
    # 0x3f (00111111) = '0', 0x06 (00000110) = '1'
    # 下方範例為手動點亮 [1, 2, 3, 4] 的段碼圖案
    device.write([0x06, 0x5b, 0x4f, 0x66])
    sleep(1)

    # --- F. 清除畫面 ---
    # 傳入四個 0 關閉所有段碼
    device.write([0, 0, 0, 0])

# 執行演示
# if __name__ == "__main__":
try:
    tm1637_comprehensive_demo()
except KeyboardInterrupt:
    device.write([0, 0, 0, 0])