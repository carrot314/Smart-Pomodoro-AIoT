# Devices 應用 (邊緣設備管理系統)

`devices` 是 Smart Pomodoro 專案中負責管理與維護 IoT 物聯網裝置（如 ESP32 番茄鐘硬體、ESP32-CAM）的核心 Django 應用。本模組涵蓋了設備的 CRUD 管理、WebSocket 即時通訊、UDP 區域網路配對廣播、以及安全憑證 (Key) 的配發流程。

---

## 1. 核心功能與機制

### 1.1 裝置管理 (Device Management)
*   **RESTful API**: 提供標準接口進行裝置的建立、查詢、更新與刪除。
*   **擁有者綁定**: 裝置在建立時會強制綁定至當前登入使用者 (`owner`)。
*   **狀態監控**: 即時記錄裝置的在線狀態 (`is_online`)、最後上線時間 (`last_seen`) 以及是否已領取憑證 (`is_provisioned`)。
*   **自動清理**: 伺服器啟動時會自動偵測並清理資料庫中的「殭屍在線狀態」，確保數據準確。

### 1.2 區網設備廣播與配對 (UDP Pairing)
*   **廣播控制 (`broadcaster.py`)**: 允許透過 API (`/api/devices/broadcast/`) 手動啟動或關閉背景 UDP 廣播服務，協助新設備發現伺服器。
*   **配對監聽 (`DevicePairingConsumer`)**: 
    *   **端點**: `ws://<host>/devices/ws/pairing/`
    *   網頁端連線後，後端會啟動非阻塞的 UDP Socket 監聽區網廣播 (Port 50005)，接收到設備資訊後即時推送至前端。

### 1.3 雙向狀態同步 (WebSocket Status Sync)
*   **裝置連線端點**: `ws://<host>/devices/ws/status/<device_id>/`
*   **身分驗證**: 設備必須在 Header 提供 `X-Device-Key` 進行校驗。
*   **即時校時**: 設備首次連線成功時，伺服器會自動下發當前系統時間供設備校時。
*   **心跳看門狗 (Heartbeat Watchdog)**: 
    *   內置背景監控任務，若設備超過 90 秒未發送 `ping`，伺服器將主動斷開連線並更新在線狀態。
*   **串流註冊 (`stream_info`)**: 攝影機設備連線後會回報自身的串流位址，存入 Cache 供後續 AI 分析使用。

### 1.4 安全憑證配發 (One-time Provisioning)
*   **閱後即焚**: 提供專用端點 `/api/devices/check_key/<device_id>/` 供設備查詢其專屬 Key。
*   **安全性**: Key 僅限成功領取一次，領取後 `is_provisioned` 將設為 True，防範重覆領取或盲猜攻擊。

### 1.5 邊緣 AI 視訊分析整合
*   **非同步事件轉譯**: 
    *   當 AI Worker 辨識出特定事件（如無人、睡覺、人回來）後，會透過 Channel Layer 廣播至 `pomodoro_{user_id}` 頻道。
    *   `DeviceStatusConsumer` 會接收此事件，並根據邏輯轉譯為 `pomo_cmd` 指令（如 `pause`, `resume`）即時推播給對應的 ESP32 硬體，驅動設備端番茄鐘狀態切換。
*   **連動管理**: 當硬體端手動停止番茄鐘或意外斷線時，系統會自動通知 Vision Manager 回收對應的 AI 運算資源。

---

## 2. 應用架構與規範

### 2.1 目錄結構說明
- `models.py`: 核心資料表 `Device`，定義 ID、名稱、類型、憑證 (Key) 與在線欄位。
- `authentication.py`: DRF 自定義認證後端，實作基於 `X-Device-ID` 與 `X-Device-Key` 的 Header 驗證。
- `consumers.py`: 處理 WebSocket 邏輯，包含 UDP 監聽與設備狀態維護。
- `views.py`: 包含裝置 CRUD (ViewSet)、廣播控制、以及 Key 檢核 API。
- `docs.py`: 配合 `drf-spectacular` 產生的 API 文檔，含虛擬端點用於展示 WebSocket 通訊協議。
- `broadcaster.py`: 背景腳本，負責執行 UDP 廣播。

### 2.2 開發指南
- **API 文檔**: 任何對 WebSocket 協議的變更，應同步更新 `docs.py` 中的 Schema 定義。
- **權限控制**: 除 `check_key` 端點外，其餘 REST API 均需 `IsAuthenticated` 權限。
- **心跳機制**: 設備端開發應確保每 30-60 秒發送一次 `ping` 訊息以維持連線。
