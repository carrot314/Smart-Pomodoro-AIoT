# ESP32 mpremote 自動偵測 COM 操作手冊

## 目的

ESP32 在不同電腦或不同 USB 孔可能會顯示成不同 COM，例如在家是 COM5，在學校是 COM6。

使用 `mpremote` 時可以不指定 COM，讓它自動尋找目前連上的 MicroPython 裝置，避免每次都手動改指令。

## 前置確認

確認已安裝 `mpremote`：

```powershell
pip install mpremote
```

確認 ESP32 已接上電腦，且沒有其他程式占用序列埠，例如：

- 另一個 PowerShell 的 `mpremote`
- Thonny
- Arduino IDE Serial Monitor
- VS Code Serial Monitor

## 自動偵測 COM

直接執行：

```powershell
mpremote
```

成功時會看到類似：

```text
Connected to MicroPython at COM5
```


或：

```text
Connected to MicroPython at COM6
```

這代表 `mpremote` 已自動找到目前的 ESP32。

離開互動 shell：

```text
Ctrl + ]
```

## 只更新自動重新註冊邏輯

如果只要更新「後端刪除裝置後，ESP32 自動清 key 並重新進入註冊模式」相關檔案，使用以下指令。

這組指令不會覆蓋板子上的 `config.json`，比較安全：

```powershell
mpremote fs cp firmware_esp/apps/register_app.py :apps/register_app.py
mpremote fs cp firmware_esp/apps/ws_app.py :apps/ws_app.py
mpremote reset
```

更新後，ESP32 重啟時會載入新版程式。

## 完整同步韌體

若需要完整同步主要程式與 app 目錄，可使用：

```powershell
mpremote fs cp -r firmware_esp/apps :apps
mpremote fs cp firmware_esp/main.py :main.py
mpremote reset
```

不建議直接覆蓋 `config.json`，因為板子上的 `config.json` 可能已保存後端發放的 device key。

## 需要更新 config.json 時

如果只要更新後端 IP，不覆蓋其他設定與 key，可以用：

```powershell
mpremote exec "import ujson; f=open('config.json'); c=ujson.load(f); f.close(); c['server']['url']='[IP_ADDRESS]'; c['server']['port']=8080; f=open('config.json','w'); ujson.dump(c,f); f.close(); print(c)"

mpremote connect COM5 fs cat config.json

```

請把 `192.168.67.149` 換成目前電腦的 Wi-Fi IPv4。

查詢目前電腦 IP：

```powershell
ipconfig | findstr IPv4
```

## 清空後端資料
進入 Django Shell 刪掉剛才產生的那個「半殘」身分：

```powershell
uv run python manage.py shell
```

輸入：

```python
from devices.models import Device
Device.objects.all().delete()
print("後端已乾淨")
exit()
```

執行後端

```powershell
uv run python manage.py runserver 0.0.0.0:8080
```

## 清除 ESP32 key，手動重新配對

如果裝置已被後端刪除，但 ESP32 還保存舊 key，可以手動清除：

```powershell
mpremote exec "import ujson; f=open('config.json'); c=ujson.load(f); f.close(); c['info']['key']=''; f=open('config.json','w'); ujson.dump(c,f); f.close(); print(c)"
mpremote reset

mpremote connect COM5 fs cat config.json

```

重啟後，ESP32 會自動進入註冊流程並重新送 UDP 廣播。

## 常見錯誤

### no device found

```text
mpremote: no device found
```

可能原因：

- ESP32 沒接好
- USB 線只支援充電，不支援資料
- 驅動未安裝
- 板子還在重啟中

可先重新插拔 USB，再執行：

```powershell
mpremote
```

### COM 被占用

```text
mpremote: failed to access COM5 (it may be in use by another program)
```

可能原因：

- 已經有一個 `mpremote` shell 開著
- Thonny 或 Serial Monitor 正在占用 COM

處理方式：

1. 關閉其他序列埠工具。
2. 如果正在 `mpremote` 互動 shell，按：

```text
Ctrl + ]
```

3. 重新執行指令。

### 自動偵測抓錯設備

如果電腦同時接了多個 MicroPython 裝置，建議改成手動指定：

```powershell
mpremote connect COM5 fs cp firmware_esp/apps/ws_app.py :apps/ws_app.py
```

查詢目前序列埠：

```powershell
python -m serial.tools.list_ports
```

或：

```powershell
Get-PnpDevice -Class Ports
```

## 建議日常流程

一般只更新這兩個檔案即可：

```powershell
mpremote fs cp firmware_esp/apps/register_app.py :apps/register_app.py
mpremote fs cp firmware_esp/apps/ws_app.py :apps/ws_app.py
mpremote reset
```

如果更新後要看 ESP32 log：

```powershell
mpremote
```

看到互動 shell 後，若要讓板子重啟並觀察開機 log：

```text
Ctrl + D
```

離開互動 shell：

```text
Ctrl + ]
```
