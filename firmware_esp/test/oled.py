import time

from machine import I2C, Pin
from ssd1306 import SSD1306_I2C

# 1. 初始化 I2C (請根據你實際使用的開發板腳位修改 scl 與 sda)

i2c = I2C(0, scl=Pin(22), sda=Pin(21))



# 2. 初始化 OLED (解析度 128x64)

oled = SSD1306_I2C(128, 64, i2c)



# --- 測試 1：全螢幕點亮 (檢查壞點) ---

print("正在測試：全螢幕亮起...")

oled.fill(1)  # 填滿數值 1 (點亮所有像素)

oled.show()   # 將畫面送到螢幕上



# 給你 10 秒鐘的時間仔細觀察螢幕上是否有黑色的點

time.sleep(10) 



# --- 測試 2：全螢幕變暗 (檢查亮點) ---

print("正在測試：全螢幕變暗...")

oled.fill(0)  # 填滿數值 0 (關閉所有像素)

oled.show()



print("測試完成！")