#!/bin/bash

# 定義要在 ESP32 上執行的 Python 代碼
PY_CODE=$(cat << 'PYTHON'
import os

def rm_rf(path):
    try:
        # 獲取路徑下的所有項目
        for entry in os.ilistdir(path):
            name = entry[0]
            mode = entry[1]
            full_path = f"{path}/{name}" if path != "/" else name
            
            if mode & 0x4000:  # 0x4000 代表目錄
                rm_rf(full_path)
                os.rmdir(full_path)
            else:
                os.remove(full_path)
    except Exception as e:
        print(f"處理 {path} 時發生錯誤: {e}")

# 主清理邏輯
keep = ("boot.py", "main.py")
items = os.listdir()

print("--- 開始清理 ESP32 檔案系統 ---")
for item in items:
    if item not in keep:
        try:
            # 檢查是否為目錄
            if os.stat(item)[0] & 0x4000:
                rm_rf(item)
                os.rmdir(item)
                print(f"[已刪除目錄] {item}")
            else:
                os.remove(item)
                print(f"[已刪除檔案] {item}")
        except Exception as e:
            print(f"[失敗] 無法刪除 {item}: {e}")
print("--- 清理完成 ---")
PYTHON
)

# 使用 uv 執行 mpremote 指令
uv run mpremote exec "$PY_CODE"

# 最後顯示剩餘檔案確認
echo "目前檔案列表："
uv run mpremote ls

uv run python update2mpy.py
