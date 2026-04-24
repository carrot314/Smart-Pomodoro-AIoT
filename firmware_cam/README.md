# ESP32-CAM 韌體說明 (MicroPython)

本目錄包含運行於 ESP32-CAM 上的 MicroPython 原始碼。此韌體採用與主控端 (`firmware_esp`) 相同的模組化架構，但針對無螢幕、高效能影像傳輸的需求進行了簡化與優化，專注於 MJPEG 影像串流與 AI 協同工作。

## 📂 目錄結構

- `main.py`: 系統入口與應用管理器 (`AppManager`)。負責初始化背景服務、調度各 App 生命週期，並提供全局日誌記錄。
- `config.json`: 設備運行時的實際配置，包含 Wi-Fi 憑證、伺服器資訊與相機參數。
- `vision_config.yaml`: 視覺辨識相關的進階參數配置。
- `apps/`: 功能模組目錄。
  - `__init__.py`: 定義啟用的應用程式清單與加載順序。
  - `wifi_app.py`: Wi-Fi 連線守護進程，支援斷線自動重連。
  - `ws_app.py`: WebSocket 通訊服務。負責與後端握手、維持心跳、時間同步，並在連線成功後回報 MJPEG 串流位址。
  - `mjpeg_app.py`: **核心影像服務**。負責初始化相機硬體、啟動 HTTP MJPEG 伺服器，並生成隨機安全路徑以供影像傳輸。
  - `register_app.py`: 自動註冊服務。在缺少 `key` 的情況下，透過 UDP 廣播與 HTTP 輪詢自動完成設備領牌。
- `libs/`: 共享庫與驅動。
  - `base_app.py`: 應用程式基類，定義 `on_start`, `on_background_loop`, `on_stop` 等生命週期。
  - `wlan_manager.py`: 封裝底層連線與伺服器 UDP 發現機制。
  - `async_websocket_client/`: 非同步 WebSocket 客戶端實作。
  - `abc.py`, `typing.py`: 針對 MicroPython 環境的型別與類別修飾假模組。

## 🏗 核心架構：無 UI 的 AppManager

與主控端不同，ESP32-CAM 版本的 `AppManager` 移除了所有圖形界面 (GUI) 與按鍵輸入邏輯，轉而強化**背景穩定性**：

1.  **事件驅動架構**：所有應用程式繼承 `BaseApp`，由 `AppManager` 統一調發 `on_background_loop`。
2.  **自動發現機制**：若 `config.json` 中的伺服器 IP 失效，`WsApp` 會啟動 UDP 監聽 (Port 50000) 來自動尋找區域網路內的 Smart Pomodoro 伺服器。
3.  **安全性傳輸**：`MjpegApp` 每次啟動都會生成一個 8 位數的隨機 Token 作為 URL 路徑（例如 `http://<IP>/<TOKEN>`），防止未經授權的影像存取。

## 📸 相機配置 (Camera Config)

系統支援在 `config.json` 中動態調整相機品質，以平衡頻寬與效能：

| 參數 | 預設值 | 說明 |
| :--- | :--- | :--- |
| `framesize` | `VGA` | 解析度。支援 `CIF`, `VGA`, `SVGA`, `UXGA` 等。 |
| `fb_count` | `2` | 幀緩衝區數量。增加可提升連讀，但會消耗更多記憶體。 |
| `fps` | `10` | 目標幀率。系統會根據此值計算 `stream_delay_ms`。 |

## 🔗 自動註冊流程

1.  **偵測**：`RegisterApp` 檢查 `config.json` 是否有 `info.key`。
2.  **廣播**：若無 Key，對 Port 50005 發送包含 Chip ID 的 UDP 廣播。
3.  **獲取**：同步輪詢後端 `/devices/check_key/` 接口。
4.  **保存**：取得 Key 後自動寫入檔案系統並觸發 WebSocket 連線。

## 🛠 硬體接線與燒錄

> **目標硬體**：AI-Thinker ESP32-CAM 或相容模組。

- **影像傳輸**：建議使用 5V 供電以確保相機運作穩定。
- **偵錯介面**：使用 TTL 轉 USB 連接 `U0R` (Pin 3) 與 `U0T` (Pin 1)，鮑率 `115200`。
- **燒錄說明**：參考根目錄 `esptool/` 下的指令進行 MicroPython 韌體與檔案上傳。

## 🔧 配置範例 (`config.json`)

```json
{
  "wifi": {
    "ssid": "您的_SSID",
    "password": "您的_PASSWORD"
  },
  "camera": {
    "framesize": "VGA",
    "fps": 10,
    "fb_count": 2
  },
  "server": {
    "url": "伺服器位址",
    "port": 8080
  },
  "boot": {
    "debug": true,
    "background_apps": [
      "wifi_app",
      "ws_app",
      "mjpeg_app",
      "register_app"
    ]
  }
}
```
