# Pomodoros 應用 (番茄鐘核心業務系統)

`pomodoros` 是 Smart Pomodoro 專案中負責核心番茄鐘業務邏輯的 Django 應用。本模組涵蓋了番茄鐘紀錄的 CRUD 管理、標籤 (Tag) 管理、透過 WebSocket 提供前端的即時計時器控制，以及整合邊緣 AI 的視覺分析背景任務管理 (Vision Manager)。

---

## 1. 核心功能與機制

### 1.1 番茄鐘紀錄與管理 (Pomodoro Management)
*   **RESTful API**: 提供標準接口進行番茄鐘的查詢、建立、更新與刪除。
*   **多維度關聯**: 每筆紀錄均綁定使用者，並可選擇性關聯至特定的硬體設備 (`device`) 或攝影機 (`camera`)。
*   **詳細追蹤**: 記錄完整的狀態切換軌跡 (`history`)、完成狀態、結束原因、標籤以及系統生成的專注統計。

### 1.2 標籤系統 (Tags API)
*   支援對番茄鐘進行分類標籤，方便日後進行多維度的數據統計與趨勢分析。

### 1.3 網頁即時計時控制 (WebSocket Timer)
*   **端點**: `ws://<host>/pomodoros/ws/timer/`
*   **即時狀態機 (`PomodoroConsumer`)**: 
    *   支援 `start`、`pause`、`resume`、`stop` 指令。
    *   伺服器以非同步背景任務 (Loop) 定期推送最新的倒數狀態（剩餘時間、當前階段、目標週期等）。
    *   番茄鐘正常完成或因故中斷時，系統會自動將完整的 `history` 軌跡持久化至資料庫。

### 1.4 業務邏輯橋接與統計 (`services.py`)
*   **異步數據處理**: 提供 `acreate_pomodoro` 與 `aupdate_pomodoro` 作為 ORM 異步操作的橋樑。
*   **生涯統計維護 (`update_user_stats`)**: 
    *   當番茄鐘成功完成後，系統會自動更新使用者的總專注時長 (`total_focus_minutes`)、當前連續天數 (`current_streak`) 與歷史紀錄。
    *   內置 `rebuild_user_stats` 工具，可從過往歷史紀錄中精確重建用戶統計數據。
*   **硬體適配**: `/pomodoros/device-upload/` 端點支援硬體設備透過 HTTP 上傳其離線或同步完成的番茄鐘紀錄。

### 1.5 邊緣 AI 視訊分析與多進程管理 (Vision Manager)
*   **動態進程管理**: 透過 `python manage.py run_vision_manager` 指令啟動。
*   **雙向同步**: 
    *   當 Vision Worker 解析出疲勞事件時，會廣播至 `pomodoro_{user_id}` 頻道。
    *   `PomodoroConsumer` 接收後會驅動伺服器端番茄鐘狀態機自動暫停/恢復。
    *   同時，`DeviceStatusConsumer` (位於 `devices` 模組) 也會接收此事件並發送指令給 ESP32 硬體，確保軟硬體狀態高度同步。

---

## 2. history 欄位設計與數據模型

`history` 欄位是番茄鐘的核心數據，記錄了每一次狀態切換的精確事件。

### 2.1 DB 儲存格式 (原始)
每筆 history entry 儲存三個欄位：
```json
{"time": 1776304800.0, "change": [0, 2], "msg": "[102]今天很累"}
```
- `time` (float): 事件發生的 Unix 時間戳。
- `change` ([int, int]): 狀態轉換 `[from, to]`（整數值對應 `PomodoroState`）。
- `msg` (str|null): 格式為 `[操作代號]用戶備註`。

### 2.2 API 輸出格式 (語義化時間段)
當透過 GET 取得時，系統會自動將原始事件序列轉換為直觀的**時間段模型**：
```json
{
  "start_time": "2026-04-16T10:00:00+08:00",
  "end_time": "2026-04-16T10:30:00+08:00",
  "state": "WORK",
  "duration": 30.0,
  "action_code": 102,
  "action_name": "用戶主動暫停",
  "note": "今天很累"
}
```
- `action_name`: 由系統根據 `action_code` 查表生成，**不存入資料庫**以保持數據精簡。
- `duration`: 自動計算的持續分鐘數。

### 2.3 操作代號 (ActionCode)
定義於 `action_codes.py`，用於區分用戶手動操作與 AI 自動觸發：
- **101-103**: 用戶主動停止/暫停/恢復。
- **201-204**: AI 偵測無人臉/睡著/打哈欠/使用者回來。

---

## 3. 目錄結構與開發規範

- `models.py`: 包含 `Pomodoro`、`Tag` 以及結束原因 `EndReason` 定義。
- `history_utils.py`: 核心清洗工具，處理 `history` 的語義化轉換與統計計算。
- `services.py`: 封裝跨模組調用的業務邏輯，含 AI 任務控制與使用者統計維護。
- `management/commands/run_vision_manager.py`: 負責協調疲勞分析子進程的動態生命週期管理。

### 開發規範
- 任何針對 `history` 數據結構的異動，需同步更新 `history_utils.py` 與 `README.md`。
- 業務邏輯應優先封裝於 `services.py` 中，避免在 Consumer 或 View 中直接操作複雜的 ORM 或外部系統。
