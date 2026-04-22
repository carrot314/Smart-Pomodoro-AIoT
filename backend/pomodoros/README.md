# Pomodoros App

`pomodoros` 是 Smart Pomodoro 專案中負責核心番茄鐘業務邏輯的 Django 應用程式。本模組涵蓋了番茄鐘紀錄的 CRUD 管理、標籤 (Tag) 管理、透過 WebSocket 提供前端的即時計時器控制，以及整合邊緣 AI 的視覺分析背景任務管理 (Vision Manager)。

## 🎯 核心功能

1. **番茄鐘紀錄與管理 (Pomodoro Management)**
   - 提供標準的 RESTful API，讓前端進行番茄鐘的查詢、建立、更新與刪除。
   - 所有紀錄皆綁定使用者，並可選擇性關聯至特定的硬體設備 (`device`) 或攝影鏡頭 (`camera`)。
   - 記錄詳細的資料：歷史軌跡 (`history`)、完成狀態、結束原因、標籤與摘要。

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

5. **邊緣 AI 視訊分析與多進程管理 (Vision Manager)**
   - **動態進程管理**: 透過 `python manage.py run_vision_manager` 執行駐留管理程式。
   - 全面運用 Django Channels (`vision_manager_events` 群組) 動態監聽設備註冊。根據事件動態分配、回收 OpenCV / MediaPipe 的非同步多進程解析資源。
   - 當解析出疲勞事件（如無人、睡覺、人回來）時，會將結果廣播至 `pomodoro_{user_id}` 頻道，並由 `PomodoroConsumer.cam_result()` 接收，直接驅動番茄鐘的自動暫停/恢復狀態機。

---

## 📊 history 欄位設計

`history` 是番茄鐘的核心資料，記錄每一次狀態切換事件。

### DB 儲存格式（原始）

每筆 history entry 儲存三個欄位：

```json
{"time": 1776304800.0, "change": [0, 2], "msg": "[102]今天很累"}
```

| 欄位 | 類型 | 說明 |
|:------|:------|:------|
| `time` | float | 狀態切換發生的 Unix 時間戳 |
| `change` | [int, int] | 狀態轉換 `[from, to]`，整數值對應 `PomodoroState` |
| `msg` | str\|null | 操作資訊，格式為 `[代號]用戶備注`，可為 null |

### API 輸出格式（語義化時間段）

GET 取得時，`history_utils.clean_history()` 將原始格式轉為更直觀的**時間段模型**：

```json
{
  "start_time": "2026-04-16T10:00:00+08:00",
  "end_time":   "2026-04-16T10:30:00+08:00",
  "state":      "WORK",
  "duration":   30.0,
  "action_code": 102,
  "action_name": "用戶主動暫停",
  "note":       "今天很累"
}
```

| 欄位 | 說明 |
|:------|:------|
| `start_time` | 進入此狀態的時間（ISO 8601, UTC+8） |
| `end_time` | 離開此狀態的時間，最後一筆為 `null` |
| `state` | 此時間段的狀態名稱（`IDLE`/`WORK`/`PAUSE`/`LEARNING`/`REST`） |
| `duration` | 此段持續分鐘，最後一筆為 `null` |
| `action_code` | 操作代號（唯讀，見下表），觸發此段結束的原因 |
| `action_name` | 代號說明（由查表自動生成，**不存入 DB**） |
| `note` | 用戶自訂備注（可讀寫），從 msg 的 `[code]**note**` 部分提取 |

### 操作代號 (ActionCode) 對照表

定義於 `action_codes.py`，統一供 `consumers.py` 與 `history_utils.py` 引用：

| 代號 | 常數名 | 說明 |
|:---:|:------|:------|
| `100` | `USER_NOTE` | 無特定動作，僅有用戶備注 |
| `101` | `USER_STOP` | 用戶主動停止 |
| `102` | `USER_PAUSE` | 用戶主動暫停 |
| `103` | `USER_RESUME` | 用戶主動恢復 |
| `201` | `NOFACE` | AI 偵測無人臉 |
| `202` | `SLEEP` | AI 偵測睡著 |
| `203` | `YAWN` | AI 偵測打哈欠 |
| `204` | `AI_RESUME` | AI 偵測使用者回來自動恢復 |

### msg 儲存規則

| 情況 | DB 儲存 |
|:------|:------|
| 有 `action_code`，無 `note` | `[102]` |
| 有 `action_code`，有 `note` | `[102]今天很累` |
| 無 `action_code`，有 `note` | `[100]用戶自由備注`（自動補 USER_NOTE） |
| 兩者皆無 | `null` |

### PATCH 寫回說明

前端可直接將 GET 取得的語義化格式（含 `start_time`/`state`）原地修改後 PATCH 回後端，Serializer 的 `to_internal_value` 會自動呼叫 `reverse_clean_history` 還原為 DB 格式。

- `action_code` / `action_name` / `duration` 為唯讀，前端不可修改
- `action_name` 為純展示，PATCH 時會忽略
- `note` 可修改，寫回時嵌入 `msg`

---

## 📂 目錄結構

| 檔案 | 說明 |
|:------|:------|
| `models.py` | 核心資料表，包含 `Pomodoro` 與 `Tag` |
| `action_codes.py` | 操作代號定義（`ActionCode`），供 `consumers.py` 與 `history_utils.py` 統一引用 |
| `history_utils.py` | `clean_history` / `reverse_clean_history` / `compute_stats`，負責 `history` 的語義化轉換與統計計算 |
| `serializers.py` | API 資料轉換與校驗，自動處理 history 格式轉換與標籤同步關聯 |
| `views.py` | RESTful API 端點 (`PomodoroView`, `TagView`, `DeviceUploadPomodoroView`) |
| `consumers.py` | `PomodoroConsumer` — 非同步 WebSocket 番茄鐘計時與控制的狀態機 |
| `routing.py` | WebSocket 路由配置 |
| `services.py` | 核心業務邏輯橋接層，解耦各 app 相依性 |
| `filters.py` | API 過濾器（時間段、標籤等） |
| `docs.py` | `drf-spectacular` OpenAPI 文件定義中心 |
| `management/commands/run_vision_manager.py` | 動態管理疲勞分析子進程的 Django Management 指令 |

## 🛠️ 開發與撰寫規範

- 新增或異動 API / WebSocket 行為時，必須同步修改 `docs.py` 中對應的 Schema。
- 操作代號（`ActionCode`）僅在 `action_codes.py` 中定義，其他地方一律 import，禁止重複定義。
- `history` 的 DB 格式只包含 `{time, change, msg}` 三個欄位，禁止由任何地方向 DB 寫入其他欄位。
- 通用或跨 app 有依賴的邏輯請集中存放於 `services.py` 進行封裝以便未來重用與測試。
