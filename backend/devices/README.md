# Devices App

`devices` 是 Smart Pomodoro 專案中負責管理與維護 IoT 物聯網裝置（如 ESP32 番茄鐘硬體）的核心 Django 應用程式。本模組涵蓋了設備的 CRUD 管理、WebSocket 即時通訊、UDP 區域網路配對廣播，以及裝置初次註冊憑證（Key）的配發流程。

## 🎯 核心功能

1. **裝置管理 (Device Management & CRUD)**
   - 提供標準的 RESTful API，讓前端進行裝置管理的建立、查詢、更新、刪除。
   - 所有裝置預設綁定建立時的登入使用者 (`owner`)。
   - 包含欄位狀態與時間紀錄：在線狀態、最後上線時間、啟用狀態、是否已配發 Key。

2. **區網設備廣播與配對 (UDP Pairing)**
   - **廣播控制**: 允許 API 啟動或關閉後端的 UDP 廣播服務 (`broadcaster.py`)。
   - **配對監聽**: 提供前端 WebSocket 端點 (`ws://<host>/devices/ws/pairing/`)，連線後後端會在背景啟動 UDP 監聽區網內的 ESP32 廣播（Port 50005），第一時間把發現的設備以 JSON 格式推送給前端，並隨之斷開釋放資源。

3. **雙向狀態同步與即時控制 (WebSocket Status Sync)**
   - **裝置連線端點**: `ws://<host>/devices/ws/status/<device_id>/`
   - ESP32 等實體設備由此端點建立持久連線，需提供 `X-Device-Key` Header 進行身分驗證。
   - **時間同步**: 首次連線時伺服器自動下發當前時間供設備校時。
   - **心跳機制 (Ping/Pong)**: 維持連線活躍，並且即時更新 `last_seen`。
   - **事件處理**: 支援 `stream_info` (攝影機自我註冊) 與 `pomo_state` (番茄鐘生命週期) 上報；透過 Channel Layer 接收 Vision 分析結果，轉譯為 `pomo_cmd` 推送回設備，驅動設備端番茄鐘狀態切換。番茄鐘核心管理邏輯已解耦至 `pomodoros` 模組。

4. **安全配發憑證 (One-time Provisioning)**
   - ESP32 掃描到伺服器後，因為沒有 Token 無法直接註冊，故會以自己的 `chip_id` 輪詢查詢自己的 Key。
   - 端點：`/devices/check_key/<device_id>/`。
   - 使用者在前端將此新增進帳戶後，設備輪詢即會收到專屬 `key`，而且此 Key 只能**領取一次（閱後即焚標記）**，保障資訊安全並防禦盲猜攻擊。

5. **邊緣 AI 視訊分析整合 (Vision Worker)**
   - **動態進程管理**: 透過 `python manage.py run_vision_manager` 指令（包含於 `pomodoros` app 中）啟動。當設備連線上線時，透過 Django Channels 通知 Vision Manager 動態分配或回收多進程 OpenCV 解析資源。
   - **參數化配置**: 所有偵測與超時參數可統一由 `vision_config.yaml` 自訂。
   - **串流解析與 Channels 推播**: ESP32 設備透過 WS 發送 `{"type": "stream_info", "ip": ..., "path": ...}` 後，後端將其解析為影像串流位址並發布至 Cache 供 Vision Manager 啟動 MediaPipe 模型。辨識結果會以非同步的方式，透過 Django Channels 的原生 `group_send` 廣播至專屬 `pomodoro_{user_id}` 頻道，由 `PomodoroConsumer` 的 `cam_result` 方法接收後驅動業務邏輯。

## 📂 目錄結構

- `models.py`: 核心資料表 (`Device`)，存放裝置名稱、類型、憑證 (Key) 與在線記錄。
- `serializers.py`: API 資料轉換邏輯。對於剛新增的設備會有特定的防禦機制去隱藏系統自動生成的 Key。
- `authentication.py`: DRF 自訂認證後端，實作基於 `X-Device-ID` 與 `X-Device-Key` 的身分驗證機制。
- `filters.py`: 提供裝置列表的查詢過濾器（如依裝置類型、在線狀態過濾）。
- `views.py`: 涵蓋 RESTful API 端點與特定功能的 API 視圖 (BroadcastControlView, DeviceCheckKeyView)。
- `consumers.py`: WebSocket 連線邏輯。`DevicePairingConsumer` 負責非阻塞的 UDP Socket 監聽；`DeviceStatusConsumer` 負責心跳維持與攝影機 `stream_info` 自我註冊。
- `routing.py`: WebSocket 路由配置清單。
- `docs.py`: `drf-spectacular` 的 Swagger UI 相關註解配置中心。因為 OpenAPI 原生不支援 WS，這裡使用了虛擬的 GET Endpoint 配合 Mock 產生 WebSocket 的通訊協定文件。
- `broadcaster.py`: 獨立的子程序腳本，負責 UDP 發送廣播封包等環境配置。
- `vision_config.yaml`: (位於 `backend/` 下) 疲勞偵測靈敏度與超時設定檔。

## 🛠️ 開發與撰寫規範

- 遵守現有 `TODO Tree` 註解規定（如將未來要抽離為設定檔案的常數定義為 `TODO`）。
- 任何針對 Device 的新操作，若有增加 API 端點，需同步於 `docs.py` 中補充 Schema 定義，以免前端使用產生誤解。
- WebSocket 的溝通協定 (發送接收的 json format) 可透過 API 文件的 `【WS】設備...` 端點查看詳細的通訊說明。
