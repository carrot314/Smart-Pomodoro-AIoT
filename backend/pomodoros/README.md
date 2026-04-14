# Pomodoros App

`pomodoros` 是 Smart Pomodoro 專案中負責核心番茄鐘業務邏輯的 Django 應用程式。本模組涵蓋了番茄鐘紀錄的 CRUD 管理、標籤 (Tag) 管理、透過 WebSocket 提供前端的即時計時器控制，以及整合邊緣 AI 的視覺分析背景任務管理 (Vision Manager)。

## 🎯 核心功能

1. **番茄鐘紀錄與管理 (Pomodoro Management)**
   - 提供標準的 RESTful API，讓前端進行番茄鐘的查詢、建立、更新與刪除。
   - 所有紀錄皆綁定使用者，並可選擇性關聯至特定的硬體設備 (`device`) 或攝影鏡頭 (`camera`)。
   - 記錄詳細的資料：長/短休息次數、歷史軌跡 (`history`)、達成狀態、以及自訂摘要與標籤。

2. **標籤管理 (Tags API)**
   - 支援對番茄鐘新增不同的分類標籤，方便日後統計與檢索。
   - 包含標籤新增、列表等操作。

3. **網頁即時計時與控制 (WebSocket Timer)**
   - **裝置連線端點**: `ws://<host>/pomodoros/ws/timer/`
   - 提供網頁前端透過 WebSocket 建立即時番茄鐘計時器 (`PomodoroConsumer`)。
   - 支援 `start`、`pause`、`resume`、`stop` 操作指令。
   - 伺服器端以背景迴圈非同步定期推送最新的倒數狀態 (剩餘時間、當前階段、目標週期數等) 回網頁端。
   - 番茄鐘結束或中斷時，自動將歷史變化儲存進資料庫。

4. **硬體設備事件與服務橋接 (Services & Interconnect)**
   - 提供專屬 API 端點 `/pomodoros/device-upload/` (`DeviceUploadPomodoroView`)，供 ESP32 設備透過 HTTP Header (`X-Device-Key`) 驗證身分，並將 MicroPython 紀元時間戳自動轉換，以利硬體上傳離線/完整番茄鐘紀錄。
   - `services.py` 封裝核心業務以供後端內部呼叫（如 `PomodoroConsumer`）：提供 `acreate_pomodoro` 與 `aupdate_pomodoro` 用來避免異步下的 ORM Lazy Loading 錯誤，並提供 `astop_vision_processing` 統一發送中斷視訊解析的事件。
   - 包含的 `aprocess_camera_event` 目前做為擴充空殼 (Stub)，以備未來實作全域統計或扣點等二次邏輯。

5. **邊緣 AI 視訊分析與多進程管理 (Vision Manager)**
   - **動態進程管理**: 透過 `python manage.py run_vision_manager` 執行駐留管理程式。
   - 全面運用 Django Channels (`vision_manager_events` 群組) 動態監聽設備註冊。根據事件動態分配、回收 OpenCV / MediaPipe 的非同步多進程解析資源。
   - 當解析出疲勞事件（如無人、睡覺、人回來）時，會將結果廣播至 `pomodoro_{user_id}` 頻道，並由 `PomodoroConsumer.cam_result()` 接收，直接驅動番茄鐘的自動暫停/恢復狀態機。

## 📂 目錄結構

- `models.py`: 核心資料表，包含 `Pomodoro` (番茄鐘) 與 `Tag` (標籤)。
- `serializers.py`: API 資料轉換與校驗邏輯，自動處理標籤的同步關聯。
- `views.py`: 涵蓋 RESTful API 端點與 ViewSet (`PomodoroView`, `TagView`)。
- `consumers.py`: `PomodoroConsumer` 負責非同步 WebSocket 番茄鐘計時與控制的狀態機。
- `routing.py`: WebSocket 路由配置清單。
- `services.py`: 重構後強化的核心業務邏輯橋接層，解耦各個 app 的相依性。
- `filters.py`: API 提供給前端自訂長度或時間段的檢索過濾。
- `docs.py`: `drf-spectacular` 的 Swagger UI 相關註解配置中心，支援虛擬的 WebSocket 通訊協定文件產出。
- `management/commands/run_vision_manager.py`: 動態管理疲勞分析子進程運作的 Django Management 指令入口點。

## 🛠️ 開發與撰寫規範

- 新增或異動 API / WebSocket 行為時，必須同步修改 `docs.py` 中對應的 Schema。
- 通用或跨 app 有依賴的邏輯請集中存放於 `services.py` 進行封裝以便未來重用與測試。
