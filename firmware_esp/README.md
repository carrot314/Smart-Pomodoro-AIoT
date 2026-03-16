# Smart Pomodoro AIoT - ESP 韌體端

本目錄存放用於 ESP 系列微控制器（如 ESP32、ESP8266）的 MicroPython / Python 開發韌體代碼。主要負責與無線網路連線、維持通訊狀態以及進行影像與資料的傳輸任務。

## 目錄結構與檔案功能

* `connect_wifi.py`: 核心網路連線腳本。負責初始化 Wi-Fi 連線，並確認遠端設備（如 ESP32-CAM 或是樹莓派伺服器）的可用性。
* `network_config.json`: 本機端網路連線設定檔，包含 Wi-Fi 帳密與預設的設備 IP 設定。

## IP 尋路機制 (IP Discovery)

在 `connect_wifi.py` 中，為了確保在動態 IP 網路環境中能穩定連線至攝影機 (CAM) 或主機端，系統實作了以下三層防護的 IP 尋找機制：

1. **本地快取讀取 (`cam_ip.txt`)**
   系統會優先嘗試讀取本地檔案系統中的 `cam_ip.txt` 來獲得上次成功連線的遠端 IP。這避免了每次重啟都需要重新廣播尋找的開銷。

2. **UDP 廣播監聽 (UDP Broadcast)**
   當本地紀錄不存在時，裝置會自動在 `0.0.0.0:50000` (Port 可以自定義) 開啟 UDP 監聽，並等待網域內的設備發送如 `CAM_IP:192.168.1.xxx` 格式的廣播封包。成功取得 IP 後會將其寫入 `cam_ip.txt` 以供下次快速使用。

3. **設定檔預設值保底**
   若廣播監聽逾時 (Timeout)，腳本會退而求其次，讀取 `network_config.json` 內的 `CAM_IP` 與 `CAM_PORT` 作為最後連線的預設嘗試。

## 完整的操作與部署步驟

以下將引導您如何從零開始部署 ESP 韌體端，並使其成功與主機或 ESP32-CAM 建立連線：

### 步驟 1: 準備 ESP 硬體與環境
1. 確保您的 ESP 控制板 (ESP32 / ESP8266) 已經刷入最新的 **MicroPython** 韌體。
2. 準備開發工具（如 Thonny IDE 或 mpremote 等），準備將電腦上的檔案上傳至 ESP 中。

### 步驟 2: 設定網路組態檔
1. 在電腦上開啟 `network_config.json` 檔案。
2. 修改 `WIFI_SSID` 與 `WIFI_PASS` 為您的 Wi-Fi 的名稱與密碼。
3. 若您想先給定一個固定的設備 IP 作為退路（保底），請設定 `CAM_IP` 與 `CAM_PORT`。
更
### 步驟 3: 上傳檔案至 ESP 開發板
將以下檔案透過開發工具（如 Thonny）上傳至 ESP 控制板的根目錄：
* `connect_wifi.py`
* `network_config.json`

### 步驟 4: 主機端 (廣播端) 實作 (可選但建議)
為了讓 ESP 自動動態取得 IP，您需要在另一台發送端設備（例如 Raspberry Pi 或是 ESP32-CAM），寫一段腳本：
1. 設備連上同一區網時，取得自身的 IP 地址。
2. 開啟 UDP Socket。
3. 持續或定期朝 `255.255.255.255` 的 `50000` Port 發送格式為 `CAM_IP:192.168.1.XXX` 的 UDP 訊息字串。

### 步驟 5: 啟動與測試連線
在您的 ESP 控制板上，可以於 REPL 終端機輸入以下指令手動測試：
```python
import connect_wifi
connect_wifi.main()
```
**或者**，若要開機自動執行，請在 ESP 的 `main.py` 內加入這兩行程式碼。

啟動後，您應該會在終端機看見流程：
1. 連線至 Wi-Fi
2. 顯示 `[IP Discovery]` 嘗試尋找本地紀錄 `cam_ip.txt`
3. 若無紀錄，顯示 `[IP Discovery] 開始監聽 UDP 廣播...`，並等待主機端廣播
4. 收到封包後，儲存為 `cam_ip.txt`，並顯示 `[PING]` 測試連線是否成功。

> 💡 **小提示**：如果廣播失敗或有問題，請確認主機的防火牆設定是否有擋下發送端的 UDP 50000 port 外送廣播。
