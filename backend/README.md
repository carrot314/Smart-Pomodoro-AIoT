# Smart Pomodoro — 後端 API 服務

> **版本：** `v0.9.0` · **語言：** Python 3.12+ · **框架：** Django 5.2 (ASGI)

Smart Pomodoro 後端是一套以 Django Channels 為核心的 AIoT 後端服務，同時提供 **HTTP REST API** 與 **WebSocket 即時通訊** 兩種協議。系統整合 ESP32 硬體裝置、AI 視覺疲勞偵測（Vision Worker）以及番茄工作法（Pomodoro Technique），幫助使用者追蹤並最佳化自己的深度工作習慣。

---

## 目錄

1. [專案概述](#1-專案概述)
2. [技術棧](#2-技術棧)
3. [專案結構](#3-專案結構)
4. [系統架構](#4-系統架構)
5. [資料模型](#5-資料模型)
6. [API 設計](#6-api-設計)
7. [核心業務流程](#7-核心業務流程)
8. [開發與部署指南](#8-開發與部署指南)
9. [模組說明](#9-模組說明)

---

## 1. 專案概述

### 用途

Smart Pomodoro 後端是整個 AIoT 生態系的中樞：

- **前端 App** 透過 REST API 管理帳號、裝置、番茄鐘記錄，透過 WebSocket 即時控制計時器
- **ESP32 硬體** 透過 WebSocket 傳遞心跳與狀態同步，並透過特殊 HTTP Header(`X-Device-Key`) 上傳完成的番茄鐘記錄
- **AI Vision Worker**（`vision-utils` 套件）透過 Channel Layer (Redis) 非同步接收攝影機串流分析結果，自動觸發番茄鐘暫停/恢復

### 核心功能

| 功能 | 說明 |
|---|---|
| 使用者認證 | 支援 `user_id` 或 `email` 登入，Knox Token（7 天 TTL，自動續期） |
| IoT 裝置管理 | 裝置配對、Token 一次性領取（閱後即焚）、在線狀態追蹤 |
| 番茄鐘計時器 | 透過 WebSocket 即時控制，整合 `pomodoro` 核心套件的狀態機 |
| AI 疲勞偵測 | 偵測無人臉 / 睡著 / 打哈欠，自動暫停/恢復番茄鐘 |
| 統計儀表板 | 每日熱力圖、連續天數 Streak、總專注時長 |
| 標籤系統 | 標籤管理、標籤共現分析 |
| UDP 廣播服務 | 讓 ESP32 在區網內自動發現伺服器 IP |
| 圖片管理 | SHA-256 去重儲存，支援自動縮圖 |

---

## 2. 技術棧

### 核心依賴

| 套件 | 版本要求 | 用途 |
|---|---|---|
| **Python** | >= 3.12 | 執行環境 |
| **Django** | >= 5.2 | Web 框架（ASGI 模式） |
| **djangorestframework** | latest | REST API 框架 |
| **django-rest-knox** | latest | Token 認證（7天TTL） |
| **daphne** | >= 4.2.1 | ASGI 伺服器 |
| **channels** | >= 4.3.2 | Django Channels（WebSocket 支援） |
| **channels_redis** | latest | Redis Channel Layer |
| **drf-spectacular** | latest | OpenAPI 3 / Swagger 文件生成 |
| **django-cors-headers** | latest | CORS 跨域處理 |
| **django-filter** | latest | DRF 查詢過濾器 |
| **django-cleanup** | >= 9.0.0 | 自動清理孤兒媒體檔案 |
| **Pillow** | latest | 圖片處理（縮圖、格式驗證） |
| **python-dotenv** | latest | 環境變數載入 |
| **websockets** | >= 16.0 | WebSocket 客戶端工具 |
| **requests** | >= 2.33.0 | HTTP 客戶端 |
| **psutil** | >= 7.2.2 | 系統網卡資訊（廣播服務使用） |
| **pomodoro** | 本地套件 | 番茄鐘狀態機核心（PomodoroTimer） |
| **vision-utils** | 本地套件 | AI 視覺疲勞偵測工具 |

### 開發依賴

| 套件 | 用途 |
|---|---|
| django-stubs >= 5.2.9 | Django 靜態型別支援 |
| django-stubs-ext >= 5.2.9 | Django Stubs 擴充 |

### 執行環境

| 組件 | 說明 |
|---|---|
| **Redis** | Channel Layer 後端，Port 6379 |
| **SQLite** | 預設開發資料庫（生產建議改用 PostgreSQL） |
| **uv** | Python 套件管理工具（取代 pip/venv） |

---

## 3. 專案結構

```
backend/
├── manage.py                 # Django 管理命令入口
├── pyproject.toml            # 專案依賴設定（uv/pip）
├── dev.sh                    # 開發環境啟動腳本（Redis + Django）
├── run.sh                    # 正式環境啟動腳本（Redis + VisionManager + Django）
├── migrate.sh                # 資料庫遷移腳本
├── .env                      # 環境變數配置（不可提交版控）
├── Smart Pomodoro API.yaml   # OpenAPI 文件匯出檔
├── vision_config.yaml        # AI Vision Worker 配置
├── db.sqlite3                # SQLite 資料庫（開發用）
├── dump.rdb                  # Redis 持久化快照（開發用）
│
├── smart_pomodoro/           # Django 主設定模組
│   ├── settings.py           # 全域設定（認證、CORS、Channels、DB 等）
│   ├── urls.py               # 主路由設定（含 Swagger UI）
│   ├── asgi.py               # ASGI 進入點（HTTP + WebSocket 路由）
│   ├── wsgi.py               # WSGI 進入點（備用）
│   └── middleware.py         # Knox Token WebSocket 認證中介軟體
│
├── accounts/                 # 使用者帳號模組
│   ├── models.py             # User 模型（AbstractUser 擴充）
│   ├── views.py              # 登入/登出/註冊/使用者 CRUD
│   ├── serializers.py        # User 序列化器（含動態模式切換）
│   ├── urls.py               # accounts 路由
│   ├── backends.py           # 自訂認證後端（user_id 或 email）
│   ├── filters.py            # 使用者查詢過濾器
│   └── validators.py         # user_id 格式驗證
│
├── devices/                  # IoT 裝置管理模組
│   ├── models.py             # Device 模型（含自動 Token 生成）
│   ├── views.py              # 裝置 CRUD、Key 領取、UDP 廣播控制
│   ├── consumers.py          # WebSocket 消費者（配對 + 狀態監控）
│   ├── authentication.py     # DeviceKeyAuthentication（HTTP Header 認證）
│   ├── broadcaster.py        # UDP 廣播服務（獨立子程序）
│   ├── serializers.py        # Device 序列化器（常規 + 註冊用）
│   ├── filters.py            # 裝置查詢過濾器
│   ├── routing.py            # WebSocket 路由設定
│   ├── urls.py               # devices REST 路由
│   └── apps.py               # AppConfig（啟動時自動重置殭屍在線狀態與廣播服務）
│
├── pomodoros/                # 番茄鐘核心業務模組
│   ├── models.py             # Tag / TagCooccurrence / Pomodoro 模型
│   ├── views.py              # REST API（CRUD + 統計儀表板）
│   ├── consumers.py          # WebSocket 計時器消費者（PomodoroConsumer）
│   ├── services.py           # 業務服務層（DB 橋樑、Vision Manager 通訊、統計）
│   ├── history_utils.py      # 歷史記錄清洗工具（clean/reverse/compute_stats）
│   ├── action_codes.py       # ActionCode 常數定義（1xx=用戶 / 2xx=AI）
│   ├── serializers.py        # 番茄鐘序列化器（建立/列表/詳情）
│   ├── filters.py            # 番茄鐘/標籤查詢過濾器
│   ├── routing.py            # WebSocket 路由設定
│   └── urls.py               # pomodoros REST 路由
│
├── filesmanage/              # 圖片檔案管理模組
│   ├── models.py             # ImageFile 模型（SHA-256 雜湊去重）
│   ├── views.py              # 圖片上傳/查詢/刪除
│   ├── handlers.py           # ImageHandler（驗證、縮圖、去重儲存）
│   ├── serializers.py        # ImageFile 序列化器
│   └── urls.py               # filesmanage 路由
│
├── common/                   # 共用工具模組
│   ├── renderers.py          # CustomJSONRenderer（回應自動注入 HTTP status code）
│   └── my_extend_schema.py   # OpenAPI Schema 輔助工具
│
└── media/                    # 使用者上傳的媒體檔案
    └── images/               # 圖片存放目錄（以 hash 命名）
```

---

## 4. 系統架構

### 4.1 C4 系統情境圖

```mermaid
C4Context
    title Smart Pomodoro 系統情境圖

    Person(user, "使用者", "操作前端 App 進行番茄工作法")
    Person(admin, "系統管理員", "透過 Django Admin 管理資料")

    System(backend, "Smart Pomodoro Backend", "Django ASGI 後端服務\n提供 REST API 與 WebSocket")

    System_Ext(esp32, "ESP32 硬體", "番茄鐘裝置 + ESP32-CAM 攝影機")
    System_Ext(redis, "Redis", "Channel Layer\n支援 WebSocket 群播")
    System_Ext(frontend, "前端 App", "Web / Mobile 使用者介面")
    System_Ext(vision, "Vision Worker\n(vision-utils)", "AI 視覺疲勞偵測\n分析攝影機串流")

    Rel(user, frontend, "使用瀏覽器或 App")
    Rel(admin, backend, "Django Admin 後台")
    Rel(frontend, backend, "HTTP REST API\nWebSocket ws://")
    Rel(esp32, backend, "HTTP (Device Key)\nWebSocket (X-Device-Key Header)")
    Rel(backend, redis, "Channel Layer\n群播 AI 事件")
    Rel(vision, redis, "推送偵測結果\n(cam_result 事件)")
    Rel(esp32, vision, "攝影機串流\nHTTP MJPEG")
```

### 4.2 容器圖（後端內部）

```mermaid
C4Container
    title Smart Pomodoro Backend 容器圖

    Container(daphne, "Daphne ASGI Server", "Python", "HTTP + WebSocket 協議路由")
    Container(django, "Django Application", "Python/Django", "業務邏輯、ORM、REST API")
    Container(channels, "Django Channels", "Python", "WebSocket 消費者管理")
    Container(redis_cl, "Redis Channel Layer", "Redis", "跨程序 WebSocket 群播")
    ContainerDb(sqlite, "SQLite", "File", "開發用資料庫\n（生產建議 PostgreSQL）")
    ContainerDb(media_fs, "Media Filesystem", "OS Filesystem", "使用者上傳的圖片")

    Rel(daphne, django, "ASGI HTTP")
    Rel(daphne, channels, "ASGI WebSocket")
    Rel(django, sqlite, "ORM / SQL")
    Rel(django, media_fs, "圖片讀寫")
    Rel(channels, redis_cl, "Channel Layer Pub/Sub")
```

### 4.3 ASGI 請求路由

所有請求先由 **Daphne** 處理協議分類再分派：

```mermaid
flowchart TD
    Client["Client Request"] --> Daphne["Daphne ASGI Server"]
    Daphne -->|HTTP| DjangoApp["Django HTTP Handler\n（REST API）"]
    Daphne -->|WebSocket| AuthStack["AuthMiddlewareStack\n（Session/Cookie）"]
    AuthStack --> KnoxMiddleware["KnoxTokenAuthMiddleware\n（?token=xxx）"]
    KnoxMiddleware --> WSRouter["URLRouter\n（WebSocket 路由）"]

    WSRouter -->|"devices/ws/pairing/"| PairingConsumer["DevicePairingConsumer\n（UDP 廣播監聽）"]
    WSRouter -->|"devices/ws/status/{id}/"| StatusConsumer["DeviceStatusConsumer\n（心跳看門狗）"]
    WSRouter -->|"pomodoros/ws/timer/"| TimerConsumer["PomodoroConsumer\n（番茄鐘計時器）"]
```

---

## 5. 資料模型

### 5.1 ER 圖

```mermaid
erDiagram
    User {
        string user_id PK "主鍵，最多20字元，僅英數字"
        string username "顯示名稱，長度150"
        string email
        string password "雜湊儲存"
        int profile_picture_id FK
        bool is_staff
        bool is_active
        float total_focus_minutes "總專注分鐘（生涯統計）"
        int current_streak "當前連續完成天數"
        int longest_streak "歷史最高連續天數"
        date last_completed_date "最近完成日期"
    }

    ImageFile {
        int id PK
        string file "圖片路徑（以hash命名）"
        string file_hash UK "SHA-256 雜湊（去重鍵）"
    }

    Device {
        string id PK "芯片ID（最多16字元）"
        string device_name
        string device_type "pomodoro / camera / other"
        string owner_id FK
        string key UK "64字元 Hex Token（自動生成）"
        bool is_active
        bool is_online
        datetime last_seen
        bool is_provisioned "是否已領取Key（閱後即焚）"
    }

    Tag {
        int id PK
        string name UK "最多255字元"
    }

    TagCooccurrence {
        int id PK
        int tag_a_id FK "id較小的標籤（強制排序）"
        int tag_b_id FK "id較大的標籤"
        int count "共現次數"
    }

    Pomodoro {
        int id PK
        string user_id FK
        string device_id FK "執行裝置（可為null）"
        string camera_id FK "攝影裝置（可為null）"
        datetime start_time
        datetime end_time
        json history "狀態切換事件列表"
        text summary "AI 生成摘要（預留）"
        bool is_completed
        string end_reason "IN_PROGRESS/COMPLETED/USER_STOP/DISCONNECTED"
    }

    PomodoroTag {
        int pomodoro_id FK
        int tag_id FK
    }

    User ||--o{ Pomodoro : "擁有"
    User ||--o| ImageFile : "頭像"
    User ||--o{ Device : "擁有"
    Device ||--o{ Pomodoro : "執行裝置"
    Device ||--o{ Pomodoro : "攝影裝置"
    Pomodoro ||--o{ PomodoroTag : "標籤關聯"
    Tag ||--o{ PomodoroTag : "標籤關聯"
    Tag ||--o{ TagCooccurrence : "共現（tag_a）"
    Tag ||--o{ TagCooccurrence : "共現（tag_b）"
```

### 5.2 Pomodoro.history 欄位格式

`history` 是一個 JSON 陣列，每筆記錄一個**狀態切換事件**：

```json
[
    { "time": 1744596000.0, "change": [0, 2], "msg": "[100]開始番茄" },
    { "time": 1744596001.0, "change": [2, 21], "msg": null },
    { "time": 1744597500.0, "change": [21, 22], "msg": null },
    { "time": 1744597800.0, "change": [22, 21], "msg": null },
    { "time": 1744599300.0, "change": [21, 1],  "msg": "[102]" },
    { "time": 1744600200.0, "change": [1, 2],   "msg": "[103]" },
    { "time": 1744600201.0, "change": [2, 21],  "msg": null },
    { "time": 1744601700.0, "change": [21, 0],  "msg": null }
]
```

| 欄位 | 說明 |
|---|---|
| `time` | Unix 時間戳（標準紀元） |
| `change` | `[from_state, to_state]` 整數狀態代碼 |
| `msg` | `[ActionCode]用戶備注` 格式，如 `[102]` 代表用戶暫停，`[201]` 代表 AI 偵測無人臉 |

#### 狀態代碼（PomodoroState）

| 代碼 | 名稱 | 說明 |
|---|---|---|
| `0` | `IDLE` | 閒置 |
| `1` | `PAUSE` | 暫停 |
| `2` | `WORK` | 工作大狀態 |
| `21` | `LEARNING` | 次級狀態：倒計時專注（計入 focus_minutes） |
| `22` | `REST` | 次級狀態：休息中 |

#### ActionCode 定義

| 代碼 | 名稱 | 類型 |
|---|---|---|
| `100` | 用戶筆記 | 用戶 |
| `101` | 用戶主動停止 | 用戶 |
| `102` | 用戶主動暫停 | 用戶 |
| `103` | 用戶主動恢復 | 用戶 |
| `201` | AI 偵測無人臉 | AI |
| `202` | AI 偵測睡著 | AI |
| `203` | AI 偵測打哈欠 | AI |
| `204` | AI 偵測用戶回來自動恢復 | AI |

---

## 6. API 設計

> 完整 OpenAPI 文件可在開發模式下存取 `http://localhost:8080/schema/swagger-ui/`

### 6.1 統一回應格式

所有 DRF 回應均由 `CustomJSONRenderer` 自動注入 HTTP 狀態碼：

```json
{
    "code": 200,
    "data": { ... }
}
```

### 6.2 HTTP REST API

#### 認證相關（`/accounts/`）

| 方法 | 路徑 | 認證 | 說明 |
|---|---|---|---|
| `POST` | `/accounts/register/` | 公開 | 使用者註冊，同時回傳 Knox Token |
| `POST` | `/accounts/login/` | 公開 | 登入（支援 `user_id` 或 `email`），回傳 Token |
| `POST` | `/accounts/logout/` | Knox Token | 登出，作廢當前 Token |
| `GET` | `/accounts/users/` | 公開 | 取得使用者列表（支援分頁與過濾） |
| `GET` | `/accounts/users/{user_id}/` | 公開 | 取得特定使用者詳情 |
| `PUT` | `/accounts/users/{user_id}/` | Knox Token（本人/管理員） | 更新使用者資訊 |
| `DELETE` | `/accounts/users/{user_id}/` | Knox Token（本人/管理員） | 軟刪除（設為 is_active=False） |
| `GET` | `/accounts/users/check/{user_id_or_email}/` | 公開 | 檢查帳號是否存在且活躍 |

**登入請求範例：**
```json
{
    "id_or_email": "carrot314",
    "password": "mypassword"
}
```

**登入回應範例：**
```json
{
    "code": 200,
    "token": "xxxxxxxx...",
    "expiry": "2026-05-01T09:00:00+0800",
    "user": {
        "user_id": "carrot314",
        "username": "carrot314",
        "email": "carrot@example.com",
        "profile_picture": "/media/images/abcdef123456.jpg",
        "is_staff": false,
        "permissions": []
    }
}
```

#### 使用者過濾參數

| 參數 | 說明 | 匹配方式 |
|---|---|---|
| `user_id` | 按 user_id 過濾 | 模糊匹配（icontains） |
| `username` | 按顯示名稱過濾 | 模糊匹配（icontains） |
| `email` | 按 Email 過濾 | 模糊匹配（icontains） |
| `page_size` | 每頁筆數 | — |

---

#### 裝置管理（`/devices/`）

| 方法 | 路徑 | 認證 | 說明 |
|---|---|---|---|
| `GET` | `/devices/` | Knox Token | 取得當前使用者的所有裝置列表 |
| `POST` | `/devices/` | Knox Token | 新增裝置（自動生成 Token Key） |
| `GET` | `/devices/{device_id}/` | Knox Token | 取得特定裝置詳情 |
| `PUT` | `/devices/{device_id}/` | Knox Token | 更新裝置資訊（如名稱、啟用狀態） |
| `DELETE` | `/devices/{device_id}/` | Knox Token | 刪除裝置 |
| `GET` | `/devices/check_key/{device_id}/` | **無需認證** | ESP32 輪詢領取 Key（閱後即焚） |
| `GET` | `/devices/broadcast/` | Knox Token | 查詢 UDP 廣播服務狀態 |
| `POST` | `/devices/broadcast/` | Knox Token | 啟動或停止 UDP 廣播服務 |

**裝置創建請求範例：**
```json
{
    "id": "AABBCCDD11223344",
    "device_name": "我的 ESP32",
    "device_type": "pomodoro",
    "is_active": true
}
```

**Key 領取回應範例（首次）：**
```json
{
    "status": "success",
    "key": "a1b2c3d4..."
}
```

---

#### 圖片管理（`/filesmanage/`）

| 方法 | 路徑 | 認證 | 說明 |
|---|---|---|---|
| `GET` | `/filesmanage/images/` | 公開 | 取得所有圖片列表 |
| `POST` | `/filesmanage/images/` | Knox Token | 上傳圖片（支援多張，自動縮圖與 SHA-256 去重） |
| `DELETE` | `/filesmanage/images/?ids=1,2,3` | Knox Token | 批量刪除圖片（Query 參數傳入 ID 列表） |

**上傳圖片（multipart/form-data）：**
- `files`: 圖片文件（可多張）
- `purpose`: 用途（`USER_PROFILE` 最大 400x400 / `BLOG_HERO` 最大 1920x1920）

---

#### 番茄鐘記錄（`/pomodoros/`）

| 方法 | 路徑 | 認證 | 說明 |
|---|---|---|---|
| `GET` | `/pomodoros/` | 公開 | 取得番茄鐘列表（分頁、多維過濾） |
| `POST` | `/pomodoros/` | Knox Token | 手動建立番茄鐘記錄 |
| `GET` | `/pomodoros/{id}/` | 公開 | 取得特定番茄鐘詳情（含清洗後的 history） |
| `PUT/PATCH` | `/pomodoros/{id}/` | Knox Token | 更新番茄鐘記錄（可修改 history 備注、標籤） |
| `DELETE` | `/pomodoros/{id}/` | Knox Token | 刪除番茄鐘記錄 |
| `POST` | `/pomodoros/device-upload/` | Device Key | ESP32 上傳完成的番茄鐘記錄（`X-Device-ID` + `X-Device-Key`） |
| `GET` | `/pomodoros/summary/` | Knox Token | 時間區間專注統計（總分鐘數、完成次數） |
| `GET` | `/pomodoros/streak/` | Knox Token | 生涯統計（連續天數、歷史最高、總時長） |
| `GET` | `/pomodoros/heatmap/` | Knox Token | 指定月份每日專注分鐘（浮點數陣列） |
| `POST` | `/pomodoros/rebuild-stats/` | Knox Token | 手動觸發生涯統計從零重算 |

**番茄鐘過濾參數：**

| 參數 | 說明 |
|---|---|
| `start_time_after` | 起始日期（YYYY-MM-DD），`>=` |
| `start_time_before` | 截止日期（YYYY-MM-DD），`<=` |
| `user` | 按 user_id 過濾 |
| `device` | 按裝置 ID 過濾 |
| `camera` | 按攝影機 ID 過濾 |
| `tags` | 按標籤名稱過濾（多個標籤為 OR 關係） |
| `is_completed` | 是否完成（`true`/`false`） |

---

#### 標籤管理（`/pomodoros/tags/`）

| 方法 | 路徑 | 認證 | 說明 |
|---|---|---|---|
| `GET` | `/pomodoros/tags/` | 公開 | 取得所有標籤（支援 `name` 模糊過濾） |
| `POST` | `/pomodoros/tags/` | Knox Token | 新增標籤 |
| `GET` | `/pomodoros/tags/{id}/` | 公開 | 取得特定標籤 |
| `PUT/PATCH` | `/pomodoros/tags/{id}/` | Knox Token | 更新標籤 |
| `DELETE` | `/pomodoros/tags/{id}/` | Knox Token | 刪除標籤 |
| `GET` | `/pomodoros/tags/stats/` | Knox Token | 取得所有標籤統計（出現次數、共現分析） |

---

#### 系統端點

| 方法 | 路徑 | 說明 |
|---|---|---|
| `GET` | `/ping/` | 健康檢查（無需認證，供 ESP32 確認服務存活） |
| `GET` | `/schema/` | 下載 OpenAPI Schema JSON |
| `GET` | `/schema/swagger-ui/` | Swagger UI（僅開發模式） |
| `GET` | `/schema/redoc/` | ReDoc 文件（僅開發模式） |
| `GET` | `/admin/` | Django 管理後台 |

### 6.3 WebSocket API

#### 裝置配對（`ws://host/devices/ws/pairing/`）

**用途：** 前端 App 連線後，後端在背景啟動 UDP 監聽（Port 50005），自動接收 ESP32 廣播並轉發給前端。

**後端 → 前端 推送：**
```json
{
    "code": 0,
    "port": 8080,
    "ip": "192.168.1.100"
}
```

---

#### 裝置狀態監控（`ws://host/devices/ws/status/{device_id}/`）

**用途：** ESP32 主動連線，傳遞心跳、上報 AI 串流資訊、接收 AI 偵測指令。

**認證方式：** URL 中含 `?token=` Knox Token（前端），或 WebSocket Header 中含 `X-Device-Key`（ESP32）

**ESP32 → 後端 訊息類型：**

| `type` | 說明 | 關鍵欄位 |
|---|---|---|
| `ping` | 心跳包 | — |
| `stream_info` | 上報攝影機串流位址 | `ip`, `port`, `path` |
| `pomo_state` | 通知番茄鐘生命週期變化 | `action: "start"\|"stop"` |

**後端 → ESP32 推送：**

| `type` | 說明 |
|---|---|
| `pong` | 心跳回應（含時間同步 datetime） |
| `pomo_cmd` | AI 觸發的番茄鐘指令（`action: "pause"\|"resume"`） |
| `error` | 認證失敗或異常訊息 |

**連線成功後立即推送：**
```json
{
    "status": "alive",
    "datetime": [2026, 4, 24, 4, 9, 51, 0, 0]
}
```

---

#### 番茄鐘計時器（`ws://host/pomodoros/ws/timer/`）

**用途：** 前端連線後可即時控制番茄鐘計時，並每秒接收狀態更新推送。

**認證方式：** `?token=<Knox Token>`（URL 查詢參數）

**前端 → 後端 訊息：**

| `action` | 說明 | 附帶欄位 |
|---|---|---|
| `start` | 啟動番茄鐘 | `device`, `camera`, `context{target_count, learning_t, short_rest_t, long_rest_t, long_rest_interval}` |
| `pause` | 暫停計時 | — |
| `resume` | 恢復計時 | — |
| `stop` | 強制停止 | — |

**start 請求範例：**
```json
{
    "action": "start",
    "device": "AABBCCDD11223344",
    "camera": null,
    "context": {
        "target_count": 4,
        "learning_t": 25,
        "short_rest_t": 5,
        "long_rest_t": 15,
        "long_rest_interval": 4
    }
}
```

**後端 → 前端 推送：**

| `type` | 說明 |
|---|---|
| `started` | 確認番茄鐘已啟動，含 pomodoro_id 與初始狀態 |
| `status` | 每秒定期推送的狀態快照 |
| `completed` | 番茄鐘正常完成所有輪次 |
| `stopped` | 番茄鐘被手動停止 |
| `error` | 錯誤訊息 |

**status 推送範例：**
```json
{
    "type": "status",
    "status": {
        "state": "WORK",
        "sub_state": "LEARNING",
        "elapsed": 123.4,
        "remaining": 1376.6,
        "round": 1,
        "target_count": 4,
        "history": [...]
    }
}
```

---

## 7. 核心業務流程

### 7.1 使用者認證流程

```mermaid
sequenceDiagram
    participant App as 前端 App
    participant Backend as Django Backend
    participant DB as Database

    App->>Backend: POST /accounts/login/\n{ id_or_email, password }
    Backend->>DB: 查詢使用者（user_id 或 email）
    DB-->>Backend: User 實例
    Backend->>Backend: check_password()
    Backend->>DB: 建立 Knox AuthToken
    DB-->>Backend: token 字串
    Backend-->>App: 200 OK\n{ token, expiry, user }

    Note over App,Backend: 後續所有請求帶上 Knox Token
    App->>Backend: Authorization: Token <knox_token>
    Backend->>DB: 驗證 Token 有效性
    DB-->>Backend: User + AuthToken
    Backend-->>App: 請求資源
```

### 7.2 ESP32 設備配對流程

```mermaid
sequenceDiagram
    participant FrontEnd as 前端 App
    participant Backend as Django Backend
    participant ESP32 as ESP32 裝置

    FrontEnd->>Backend: POST /devices/\n{ id, device_name, device_type }
    Backend->>Backend: 自動生成 Token Key
    Backend-->>FrontEnd: 201 Created\n{ id, device_name, key, ... }

    Note over Backend: is_provisioned = false

    ESP32->>Backend: GET /devices/check_key/{device_id}/
    Backend->>Backend: 查詢 Device，is_provisioned=false
    Backend->>Backend: 設定 is_provisioned=true（閱後即焚）
    Backend-->>ESP32: 200 OK\n{ status: "success", key: "xxx..." }

    Note over ESP32: 設備儲存 Key，後續用於 WS 連線

    ESP32->>Backend: WebSocket: devices/ws/status/{device_id}/\n(Header: X-Device-Key: xxx)
    Backend->>Backend: 驗證 Device ID + Key
    Backend->>Backend: 更新 is_online=true
    Backend-->>ESP32: { status: "alive", datetime: [...] }
```

### 7.3 番茄鐘即時計時流程（前端 WebSocket）

```mermaid
sequenceDiagram
    participant App as 前端 App
    participant WS as PomodoroConsumer\n(WebSocket)
    participant Timer as PomodoroTimer\n(核心套件)
    participant DB as Database
    participant Redis as Redis Channel Layer
    participant AI as Vision Worker

    App->>WS: WS Connect\n?token=<knox_token>
    WS-->>App: 連線建立

    App->>WS: { action: "start", context: {...}, camera: "camId" }
    WS->>Timer: PomodoroTimer(context).start()
    WS->>DB: acreate_pomodoro()
    WS->>Redis: astart_vision_processing(camera)
    Redis->>AI: vision_manager_event register
    WS-->>App: { type: "started", pomodoro_id: 1, status: {...} }

    loop 每秒更新
        WS->>Timer: timer.update()
        WS-->>App: { type: "status", status: {...} }
    end

    AI->>Redis: cam_result 事件 (event_code=21 睡著)
    Redis->>WS: cam_result event
    WS->>Timer: update(INTERRUPT, "[202]")
    WS->>DB: aupdate_pomodoro()
    WS-->>App: { type: "status", ai_event: "Sleeping" }

    App->>WS: { action: "resume" }
    WS->>Timer: update(START, "[103]")
    WS->>DB: aupdate_pomodoro()
    WS-->>App: { type: "status" }

    Note over Timer: target_count 全部完成
    Timer->>WS: state == IDLE
    WS->>DB: aupdate_pomodoro(is_completed=True)
    WS->>DB: update_user_stats()
    WS->>Redis: astop_vision_processing()
    WS-->>App: { type: "completed" }
```

### 7.4 ESP32 硬體驅動番茄鐘流程

```mermaid
sequenceDiagram
    participant ESP32 as ESP32 番茄鐘
    participant Cam as ESP32-CAM
    participant DevWS as DeviceStatusConsumer
    participant PomWS as PomodoroConsumer
    participant Redis as Redis Channel Layer
    participant AI as Vision Worker

    Cam->>DevWS: WS Connect\n(X-Device-Key Header)
    DevWS-->>Cam: { status: "alive" }
    Cam->>DevWS: { type: "stream_info", ip, port, path }
    DevWS->>DevWS: 寫入 Cache\n(cam_stream_{cam_id})
    DevWS-->>Cam: { type: "register_cam_ack" }

    ESP32->>DevWS: WS Connect\n(X-Device-Key Header)
    DevWS-->>ESP32: { status: "alive", datetime }

    ESP32->>DevWS: { type: "pomo_state", action: "start" }
    DevWS->>DevWS: 查詢同用戶在線攝影機
    DevWS->>Redis: astart_vision_processing(cam_device)
    Redis->>AI: vision_manager_event register

    loop AI 偵測中
        AI->>Redis: cam_result (code=20 無人)
        Redis->>DevWS: cam_result event
        DevWS-->>ESP32: { type: "pomo_cmd", action: "pause" }
    end

    ESP32->>DevWS: { type: "pomo_state", action: "stop" }
    DevWS->>Redis: astop_vision_processing()

    ESP32->>Backend: POST /pomodoros/device-upload/\n(X-Device-ID + X-Device-Key)
    Backend->>Backend: MicroPython 時間戳轉換
    Backend->>DB: PomodoroCreateSerializer.save()
    Backend-->>ESP32: 201 Created
```

---

## 8. 開發與部署指南

### 8.1 環境需求

- Python >= 3.12
- Redis Server（Port 6379）
- uv（套件管理工具）

### 8.2 環境變數設定

複製 `.env` 並修改以下變數：

```env
# Django 密鑰（生產環境必須使用強密鑰）
DJANGO_SECRET_KEY=your-strong-secret-key

# 除錯模式（開發: True，生產: False）
DJANGO_DEBUG=True

# 允許的主機（生產環境設定，空白則DEBUG模式允許所有主機）
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

# CORS 白名單（生產環境設定）
CORS_ALLOWED_ORIGINS=https://your-frontend-domain.com
```

### 8.3 開發環境啟動

```bash
# 1. 切換到 backend 目錄
cd backend/

# 2. 安裝依賴
uv sync

# 3. 執行資料庫遷移
uv run python manage.py migrate
# 或使用腳本：
bash migrate.sh

# 4. 建立管理員帳號（可選）
uv run python manage.py createsuperuser

# 5. 啟動開發服務（Redis + Django，自動管理進程）
bash dev.sh
```

`dev.sh` 會自動啟動：
1. **Redis Server**（Port 6379）
2. **Django runserver**（Port 8080，`0.0.0.0` 監聽）

停止服務按 `Ctrl+C` 即可優雅關閉所有程序。

### 8.4 正式環境啟動

```bash
bash run.sh
```

`run.sh` 會啟動：
1. **Redis Server**（Port 6379）
2. **Vision Worker Manager**（`python manage.py run_vision_manager`）
3. **Django runserver / Daphne**（Port 8080）

> **注意：** 正式環境建議使用 Daphne 直接啟動 ASGI，並配合 Nginx 反向代理。

### 8.5 API 文件

開發模式下可存取：
- **Swagger UI**：`http://localhost:8080/schema/swagger-ui/`
- **ReDoc**：`http://localhost:8080/schema/redoc/`
- **OpenAPI JSON**：`http://localhost:8080/schema/`

已匯出的 API 文件存放於：`backend/Smart Pomodoro API.yaml`

### 8.6 資料庫設定

**開發環境（SQLite，預設）：**
```python
# settings.py 中已設定 timeout=30 秒，
# 避免 ASGI 多執行緒下的 "database is locked" 問題
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
        "OPTIONS": {"timeout": 30},
    }
}
```

**生產環境（建議使用 PostgreSQL）：**
```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DB_NAME"),
        "USER": os.environ.get("DB_USER"),
        "PASSWORD": os.environ.get("DB_PASSWORD"),
        "HOST": os.environ.get("DB_HOST", "localhost"),
        "PORT": os.environ.get("DB_PORT", "5432"),
    }
}
```

### 8.7 Redis Channel Layer 設定

預設連接 `127.0.0.1:6379`，需要密碼時修改 `settings.py`：
```python
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": ["redis://:your_password@127.0.0.1:6379/0"],
        },
    },
}
```

### 8.8 Knox Token 設定

```python
REST_KNOX = {
    "TOKEN_TTL": timedelta(days=7),  # Token 有效期 7 天
    "AUTO_REFRESH": True,            # 每次有效請求自動延長期限
}
```

---

## 9. 模組說明

### 9.1 `smart_pomodoro`（主設定模組）

Django 專案入口，包含全域設定與 ASGI 路由。

| 文件 | 說明 |
|---|---|
| `settings.py` | 全域設定：已安裝 App、認證、CORS、分頁（10筆/頁）、日期格式、Channel Layer 等 |
| `urls.py` | 主路由：掛載各 App 路由，開發模式下額外掛載 Swagger UI 與媒體檔靜態服務 |
| `asgi.py` | ProtocolTypeRouter：HTTP 交給 Django，WebSocket 先走 AuthMiddlewareStack → KnoxTokenAuthMiddleware → URLRouter |
| `middleware.py` | `KnoxTokenAuthMiddleware`：從 WS 連線的 `?token=` 查詢參數解析 Knox Token，設置 `scope["user"]` |

**WebSocket 認證路徑：**
1. 先嘗試 Django 標準 Session/Cookie 認證
2. 若為匿名用戶，讀取 `?token=<knox_token>` 並驗證

---

### 9.2 `accounts`（使用者帳號模組）

管理使用者帳號的完整生命週期。

**模型特色：**
- `user_id` 作為主鍵（取代 Django 預設的整數 id），僅允許英數字且最多 20 字元
- 擴充了生涯統計欄位：`total_focus_minutes`、`current_streak`、`longest_streak`、`last_completed_date`，由 `pomodoros.services.update_user_stats` 維護

**認證後端（`UseridOrEmailBackend`）：**
- 登入時，若 username 含 `@` 則視為 Email，否則視為 `user_id`
- 與 Django 原生 `ModelBackend` 串聯作為備用

**UserSerializer 模式切換：**
- 讀取模式（預設）：回傳 `profile_picture` URL、`permissions` 列表，不回傳密碼
- 寫入模式（`create_and_update=True`）：接受 `profile_picture_id`、`password`，不回傳 `profile_picture`
- 列表模式（`short_user_info=True`）：精簡輸出，省略 `permissions`

---

### 9.3 `devices`（IoT 裝置管理模組）

管理 ESP32 等物聯網裝置的配對、認證、在線狀態與 AI 事件轉發。

**設備配對「閱後即焚」機制：**
1. 使用者透過前端 API 在後台建立裝置記錄（`is_provisioned = false`）
2. ESP32 輪詢 `GET /devices/check_key/{device_id}/` 
3. 首次成功後後端立即設 `is_provisioned = true`，之後再也無法透過此端點取得 Key

**DeviceKeyAuthentication：**
- HTTP Header: `X-Device-ID` + `X-Device-Key`
- 認證成功後 `request.user = device.owner`，`request.auth = device`
- 供 `DeviceUploadPomodoroView` 使用

**DeviceStatusConsumer 心跳看門狗：**
- 每 30 秒檢查資料庫 `last_seen` 是否距今超過 90 秒
- 超時則主動關閉 WS 連線並更新 `is_online = false`
- 使用 `last_seen` 時間戳比較防止新連線建立時的 Race Condition

**UDP 廣播服務：**
- `broadcaster.py` 作為獨立子程序運行
- 每 5 秒向區網廣播 `{code: 0, port: 8080}`（Port 50000）
- 透過 UDP Control Port（50001）接受 `PING/STOP` 指令，實現單例鎖定

**AppConfig.ready（啟動清理）：**
- Django 啟動時自動將所有 `is_online=True` 的殭屍設備重置為 `false`
- 自動啟動 UDP 廣播服務（若未運行）

---

### 9.4 `pomodoros`（番茄鐘核心業務模組）

系統最核心的模組，整合番茄工作法計時器、AI 偵測、標籤管理與統計分析。

**PomodoroConsumer（WebSocket 計時器）：**
- 依賴 `pomodoro`（本地套件）的 `PomodoroTimer` 狀態機，支援雙層狀態機（主狀態 WORK/PAUSE/IDLE + 次級狀態 LEARNING/REST）
- 每秒呼叫 `timer.update()` 推進時間，偵測到 `history` 長度增加時自動同步資料庫
- 透過 `cam_result` Channel Layer 事件接收 AI 偵測結果並驅動 timer

**History 格式雙向轉換：**
- `clean_history()`：原始 `[{time, change, msg}]` → 語義化時間段格式（含 `state`, `duration`, `action_name`）
- `reverse_clean_history()`：語義化格式 → 原始格式（API GET 後可直接修改再 PUT 回來）
- `compute_stats()`：從原始 history 計算 `focus_minutes`、`ai_pause_count`、`user_pause_count`

**生涯統計維護流程：**
1. 番茄鐘 `is_completed` 從 `False → True` 觸發（在 PomodoroSerializer.update 或 PomodoroCreateSerializer.create 中）
2. 呼叫 `update_user_stats(user_id, focus_minutes)`
3. 使用 `select_for_update()` 避免並發競態
4. 更新 `total_focus_minutes`、`current_streak`、`longest_streak`、`last_completed_date`

**標籤共現分析：**
- `TagCooccurrence` 記錄任意兩個標籤同時出現在同一番茄鐘的次數
- `tag_a.id < tag_b.id` 強制約束防止重複
- `GET /pomodoros/tags/stats/` 僅用 2 次 DB query 完成所有統計（避免 N+1）

**ESP32 時間戳轉換（`DeviceUploadPomodoroView`）：**
- MicroPython 的 Unix 紀元從 2000-01-01 00:00:00 開始（標準 Unix 是 1970-01-01）
- 需加上偏移量 `946684800 - tz_offset_seconds` 轉換為標準 Unix 時間戳

---

### 9.5 `filesmanage`（圖片檔案管理模組）

提供圖片上傳、SHA-256 去重儲存與自動縮圖功能。

**去重機制：**
- 每張圖片上傳時計算 SHA-256，若 hash 已存在則不重複儲存，直接回傳現有記錄
- 儲存路徑格式：`media/images/{hash前12字元}.{副檔名}`

**超大圖片處理：**
- 使用 Pillow 驗證格式（PNG/APNG/GIF/JPEG/WEBP），並檢查尺寸
- `e3` 錯誤碼代表圖片超出尺寸限制，自動觸發 `thumbnail()` 縮圖後重新儲存

---

### 9.6 `common`（共用工具模組）

提供跨 App 共用的基礎設施。

**CustomJSONRenderer：**
- 覆寫 DRF 的 JSON 渲染器，每個 JSON 回應（dict 格式）自動加入 `"code": <HTTP_status_code>` 欄位
- 僅在 `code` 鍵不存在時注入，避免重複

**my_extend_schema.py：**
- 封裝 `drf-spectacular` 的 `extend_schema` 工具，提供 `create_object_extend_schema` 等自訂裝飾器，統一 API 文件的描述格式

---

## 附錄：本地套件

### `pomodoro`
番茄鐘狀態機核心套件，提供 `PomodoroTimer`、`PomodoroState`、`PomodoroSignal` 等類別。

### `vision-utils`
AI 視覺疲勞偵測工具套件，提供 `FatigueDetector` 等類別，由 `run_vision_manager` management command 啟動並管理。

> ℹ️ 以上兩個套件為本專案本地套件，具體 API 請參閱各套件目錄下的 README 文件。
