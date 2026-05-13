# 智慧番茄鐘系統 (Smart Pomodoro AIoT)

> 基於邊緣計算與 AI 視覺的主動式專注力輔助系統。

[![Backend](https://img.shields.io/badge/後端-Django%205.2%20%2B%20Channels-0C4B33?style=flat-square&logo=django)](./backend/README.md)
[![Frontend](https://img.shields.io/badge/前端-React%2019%20%2B%20TypeScript-61DAFB?style=flat-square&logo=react)](./frontend/README.md)
[![ESP32](https://img.shields.io/badge/韌體-MicroPython-F37626?style=flat-square)](./firmware_esp/README.md)
[![API](https://img.shields.io/badge/API-OpenAPI%203.0-6BA539?style=flat-square&logo=openapiinitiative)](./backend/Smart%20Pomodoro%20API.yaml)

---

## 📖 項目簡介

本項目是一套**軟硬結合的 AIoT 系統**，不僅提供實體的沉浸式計時體驗，更引入**機器視覺**監測使用者精神狀態，從「被動計時」進化為「主動輔助」。

傳統番茄鐘缺乏數據記錄，純軟體番茄鐘易受手機干擾。本系統透過 ESP32 終端與邊緣伺服器（樹莓派）的聯動，提供一個**獨立、智能且注重隱私**的專注解決方案。

---

## ✨ 核心功能

| 功能 | 說明 |
|------|------|
| **🕐 即時番茄鐘** | 前端/ESP32 透過 WebSocket 與後端同步計時狀態，支援暫停/恢復/停止 |
| **🤖 AI 疲勞偵測** | ESP32-CAM 串流影像，Vision Worker (MediaPipe) 偵測閉眼/無人/打哈欠，自動暫停計時 |
| **📡 自動設備發現** | UDP 廣播機制讓 ESP32 自動發現區網伺服器 IP，免手動配置 |
| **🔒 安全設備配對** | 閱後即焚的 Device Key 機制，每台設備僅能成功領取一次 Token |
| **📊 數據可視化** | 月度熱力圖、生涯 Streak 統計、專注星系（D3.js 力導向圖） |
| **🌐 離線數據同步** | ESP32 斷線時本地緩存，恢復後自動上傳番茄鐘記錄 |
| **🏷️ 標籤共現分析** | 自動分析標籤關聯關係，視覺化為星系節點圖 |
| **🖼️ 圖片去重儲存** | SHA-256 雜湊去重，自動縮圖，避免重複上傳 |

---

## 🏗️ 系統架構

本系統採用 **邊緣計算 (Edge Computing)** 架構，分為感知執行層、核心計算層與應用層三個層次。

```mermaid
C4Context
    title Smart Pomodoro AIoT — 系統情境圖

    Person(user, "使用者", "操作前端 App 進行番茄工作法")

    System(backend, "Smart Pomodoro Backend\n(Raspberry Pi / Server)", "Django ASGI 後端\n提供 REST API + WebSocket\nPort 8080")

    System_Ext(frontend, "前端 Web App\n(React SPA)", "瀏覽器 UI\n計時器 / 統計 / 設備管理 / 專注星系")
    System_Ext(esp32, "ESP32 番茄鐘\n(firmware_esp)", "MicroPython 韌體\n物理按鈕 + OLED + RGB LED\n+ 蜂鳴器 + 數碼管")
    System_Ext(cam, "ESP32-CAM\n(firmware_cam)", "MicroPython 韌體\nMJPEG 影像串流")
    System_Ext(redis, "Redis", "Channel Layer\n跨程序 WebSocket 群播")
    System_Ext(vision, "Vision Worker\n(vision-utils)", "AI 疲勞偵測\nMediaPipe 人臉分析")

    Rel(user, frontend, "瀏覽器操作", "HTTPS/WSS")
    Rel(frontend, backend, "REST API / WebSocket", "HTTP/WS")
    Rel(esp32, backend, "心跳 / 設備配對 / 上傳記錄", "WebSocket + HTTP")
    Rel(cam, backend, "回報串流位址", "WebSocket")
    Rel(cam, vision, "MJPEG 影像串流", "HTTP Stream")
    Rel(vision, redis, "推送偵測結果", "Channel Layer")
    Rel(backend, redis, "群播 AI 事件", "Pub/Sub")
    Rel(backend, esp32, "發送番茄鐘指令\n(pause/resume)", "WebSocket Push")
```

### 通訊協議概覽

```mermaid
graph LR
    subgraph Frontend["前端 App (React)"]
        FE_WS["WebSocket\n/pomodoros/ws/timer/\n?token=KnoxToken"]
        FE_HTTP["REST API\nHTTP + Knox Token"]
    end

    subgraph ESP32["ESP32 番茄鐘"]
        ESP_WS["WebSocket\n/devices/ws/status/{id}/\nX-Device-Key Header"]
        ESP_HTTP["HTTP POST\n/pomodoros/device-upload/\nX-Device-ID + X-Device-Key"]
    end

    subgraph CAM["ESP32-CAM"]
        CAM_WS["WebSocket\n/devices/ws/status/{id}/\nX-Device-Key Header"]
        CAM_STREAM["MJPEG Stream\nHTTP"]
    end

    subgraph Backend["後端服務"]
        API["Django REST API"]
        WS["Django Channels\nWebSocket"]
        VW["Vision Worker"]
        RL["Redis Channel Layer"]
    end

    FE_HTTP --> API
    FE_WS <--> WS
    ESP_WS <--> WS
    ESP_HTTP --> API
    CAM_WS <--> WS
    CAM_STREAM --> VW
    VW --> RL
    RL --> WS
```

---

## 🛠️ 技術棧總覽

### 後端（`backend/`）

| 組件 | 技術 | 版本 |
|------|------|------|
| Web 框架 | Django | >= 5.2 (ASGI) |
| REST API | Django REST Framework | latest |
| 即時通訊 | Django Channels + Daphne | >= 4.3.2 |
| 訊息佇列 | Redis Channel Layer | latest |
| 認證 | Knox Token Auth | 7天TTL，自動續期 |
| API 文件 | drf-spectacular (OpenAPI 3) | latest |
| 語言 | Python | >= 3.12 |
| 資料庫 | SQLite（開發）/ PostgreSQL（生產）| — |

### 前端（`frontend/`）

| 組件 | 技術 | 版本 |
|------|------|------|
| 框架 | React | ^19.2.5 |
| 語言 | TypeScript | ~6.0.2 |
| 建構工具 | Vite | ^8.0.9 |
| 路由 | React Router DOM | ^7.14.2 |
| 狀態管理 | Zustand | ^5.0.12 |
| HTTP 客戶端 | Axios | ^1.15.2 |
| 資料視覺化 | D3.js | ^7.9.0 |
| CSS 框架 | TailwindCSS | ^3.4.19 |

### ESP32 番茄鐘韌體（`firmware_esp/`）

| 組件 | 技術 |
|------|------|
| 執行環境 | MicroPython (uasyncio) |
| 顯示屏 | SSD1306 OLED 128×64 (I2C) |
| 數碼管 | TM1637 4位顯示 |
| 視覺回饋 | RGB LED (PWM) |
| 音效 | 無源蜂鳴器 (PWM) |
| 開發板 | LOLIN D32 (ESP32) |
| 通訊 | WebSocket + HTTP REST |

### ESP32-CAM 韌體（`firmware_cam/`）

| 組件 | 技術 |
|------|------|
| 執行環境 | MicroPython (uasyncio) |
| 影像輸出 | MJPEG HTTP 串流 |
| 安全性 | 隨機 Token URL 路徑 |
| 開發板 | AI-Thinker ESP32-CAM |
| 通訊 | WebSocket + HTTP Stream |

---

## 📂 專案目錄結構

```
smart_pomodoro/
├── backend/                   # Django 後端服務
│   ├── accounts/              # 使用者帳號管理（Knox Token 認證）
│   ├── devices/               # IoT 裝置管理（配對 / 狀態監控 / UDP 廣播）
│   ├── pomodoros/             # 番茄鐘業務核心（計時器 WS / AI 偵測 / 統計）
│   ├── filesmanage/           # 圖片管理（SHA-256 去重 / 縮圖）
│   ├── common/                # 共用工具（CustomJSONRenderer / OpenAPI 輔助）
│   ├── smart_pomodoro/        # Django 主設定（settings / urls / asgi / middleware）
│   └── README.md              # 後端詳細文檔 ← 詳見子文檔
│
├── frontend/                  # React 前端 Web App
│   ├── src/
│   │   ├── api/               # Axios HTTP 客戶端（auth / pomodoros / devices / tags）
│   │   ├── hooks/             # useTimerSocket（WebSocket 重連管理）
│   │   ├── store/             # Zustand（authStore / timerStore）
│   │   ├── views/             # 頁面組件（Timer / Stats / Galaxy / Devices 等）
│   │   └── layouts/           # DashboardLayout（含導航鎖定機制）
│   └── README.md              # 前端詳細文檔 ← 詳見子文檔
│
├── firmware_esp/              # ESP32 番茄鐘 MicroPython 韌體
│   ├── apps/                  # 功能應用（pomodoro / wifi / ws / sync / register）
│   ├── lib/                   # 核心庫（AppManager / DeviceManager / Display 等）
│   └── README.md              # ESP32 韌體詳細文檔 ← 詳見子文檔
│
├── firmware_cam/              # ESP32-CAM MicroPython 韌體
│   ├── apps/                  # 應用（mjpeg / wifi / ws / register）
│   ├── libs/                  # 共享庫
│   └── README.md              # ESP32-CAM 韌體文檔 ← 詳見子文檔
│
├── libs/                      # 共用 Python 本地套件
│   ├── pomodoro/              # 番茄鐘狀態機核心（PomodoroTimer / State / Signal）
│   └── vision-utils/          # AI 視覺疲勞偵測（FatigueDetector）
│
├── docs/                      # 管理文檔（需求 / 設計 / 研究）
├── esptool/                   # ESP32 韌體燒錄工具
├── models/                    # AI 模型檔案
└── 開發規範.md                 # 全域開發規範（命名 / Docstring / Typing / TODO Tags）
```

---

## 🔑 核心業務流程

### 1. 使用者前端計時流程

```mermaid
sequenceDiagram
    participant U as 使用者
    participant FE as 前端 App
    participant BE as Django Backend
    participant AI as Vision Worker

    U->>FE: 登入（Knox Token）
    FE->>BE: WS 連線 /pomodoros/ws/timer/?token=xxx
    U->>FE: 點擊「開始」，設定 target_count=4, learning_t=25
    FE->>BE: { action: "start", context: {...} }
    BE-->>FE: { type: "started", pomodoro_id: 1 }
    
    loop 每秒推送
        BE-->>FE: { type: "status", state: "LEARNING", countdown: 1483 }
    end
    
    AI-->>BE: 偵測到閉眼 (code=21)
    BE-->>FE: { type: "status", ai_event: "Sleeping" }
    Note over FE: 顯示橘色警告橫幅，計時自動暫停
    
    BE-->>FE: { type: "completed" }
    Note over FE: 恭喜完成 4 個番茄！
```

### 2. ESP32 硬體設備配對流程

```mermaid
sequenceDiagram
    participant FE as 前端 App
    participant BE as Backend
    participant ESP as ESP32

    FE->>BE: POST /devices/ { id: "CHIP_ID", type: "pomodoro" }
    BE-->>FE: 201 Created（自動生成 Key，is_provisioned=false）
    
    Note over BE: 開啟 UDP 廣播（Port 50000）
    BE->>ESP: UDP 廣播 { code:0, port:8080 }
    ESP->>BE: GET /devices/check_key/CHIP_ID/
    BE-->>ESP: { status:"success", key:"SECRET_KEY" }（閱後即焚）
    Note over BE: is_provisioned=true，Key 不再可取
    
    ESP->>BE: WS /devices/ws/status/CHIP_ID/\n(Header: X-Device-Key: SECRET_KEY)
    BE-->>ESP: { status:"alive", datetime:[2026,4,24,...] }
```

### 3. AI 視覺偵測聯動流程

```mermaid
sequenceDiagram
    participant CAM as ESP32-CAM
    participant BE as Backend
    participant VW as Vision Worker
    participant Redis as Redis
    participant ESP as ESP32

    CAM->>BE: WS stream_info { ip, port, path }
    BE->>BE: 寫入 Cache (cam_stream_{id})
    
    ESP->>BE: WS { type:"pomo_state", action:"start" }
    BE->>Redis: astart_vision_processing → register
    Redis->>VW: 啟動 FatigueDetector
    VW->>CAM: 拉取 MJPEG 串流
    
    VW->>Redis: cam_result { event_type:21, event_name:"Sleeping" }
    Redis->>BE: cam_result 事件
    BE->>ESP: { type:"pomo_cmd", action:"pause" }
    BE-->>FE: { type:"status", ai_event:"Sleeping" }
```

---

## 📡 API 端點速覽

> 完整文件：[`backend/Smart Pomodoro API.yaml`](./backend/Smart%20Pomodoro%20API.yaml) | 開發時存取：`http://localhost:8080/schema/swagger-ui/`

### HTTP REST API

| 模塊 | 端點 | 說明 |
|------|------|------|
| **認證** | `POST /accounts/login/` | 登入，回傳 Knox Token（支援 user_id 或 email） |
| **認證** | `POST /accounts/register/` | 使用者註冊 |
| **認證** | `POST /accounts/logout/` | 登出，作廢 Token |
| **使用者** | `GET/PUT/DELETE /accounts/users/{id}/` | 使用者 CRUD |
| **裝置** | `GET/POST /devices/` | 裝置列表與新增 |
| **裝置** | `GET /devices/check_key/{id}/` | ESP32 領取 Key（無需認證，閱後即焚） |
| **裝置** | `POST /devices/broadcast/` | 控制 UDP 廣播服務啟停 |
| **番茄鐘** | `GET /pomodoros/` | 番茄鐘歷史列表（多維過濾） |
| **番茄鐘** | `POST /pomodoros/device-upload/` | ESP32 上傳完成記錄（Device Key 認證） |
| **統計** | `GET /pomodoros/summary/` | 時間區間專注統計 |
| **統計** | `GET /pomodoros/streak/` | 生涯 Streak + 總時長 |
| **統計** | `GET /pomodoros/heatmap/` | 月度每日熱力圖（浮點數陣列） |
| **標籤** | `GET /pomodoros/tags/stats/` | 標籤統計 + 共現分析（前 10） |
| **圖片** | `POST /filesmanage/images/` | 上傳圖片（SHA-256 去重 + 自動縮圖） |
| **系統** | `GET /ping/` | 健康檢查（無需認證，供 ESP32 使用） |

### WebSocket API

| 端點 | 用途 | 認證 |
|------|------|------|
| `ws://.../devices/ws/pairing/` | 裝置配對（接收 UDP 廣播推送） | 無需 |
| `ws://.../devices/ws/status/{id}/` | ESP32 心跳 / AI 指令下發 | X-Device-Key Header |
| `ws://.../pomodoros/ws/timer/` | 前端即時計時控制 | `?token=KnoxToken` |

---

## 🚀 快速開始

### 1. 後端服務

```bash
cd backend/
uv sync                          # 安裝依賴
cp .env .env.local               # 配置環境變數
uv run python manage.py migrate  # 資料庫遷移
bash dev.sh                      # 啟動 Redis + Django（Port 8080）
```

> 詳細說明：[backend/README.md → 開發與部署指南](./backend/README.md#8-開發與部署指南)

### 2. 前端應用

```bash
cd frontend/
npm install                      # 安裝依賴
# 可選：設定 API Base URL
echo "VITE_API_BASE_URL=http://your-backend:8080" > .env.local
npm run dev                      # 啟動開發伺服器
```

> 詳細說明：[frontend/README.md → 環境配置與安裝](./frontend/README.md#11-環境配置與安裝)

### 3. ESP32 番茄鐘韌體

1. 修改 `firmware_esp/config.json`（Wi-Fi 帳密、Server 位址）
2. 使用 `esptool/` 下的指令燒錄 MicroPython 韌體並上傳程式
3. 開機後 ESP32 自動連 Wi-Fi → 透過 UDP 廣播尋找伺服器 → 連線 WebSocket

> 詳細說明：[firmware_esp/README.md](./firmware_esp/README.md)

### 4. ESP32-CAM 韌體

1. 修改 `firmware_cam/config.json`（Wi-Fi 帳密、Server 位址、相機參數）
2. 燒錄 MicroPython 韌體並上傳程式
3. 開機後自動連線並啟動 MJPEG 串流伺服器，向後端回報串流位址

> 詳細說明：[firmware_cam/README.md](./firmware_cam/README.md)

---

## 📚 模塊文檔索引

| 模塊 | 文檔 | 說明 |
|------|------|------|
| **後端** | [backend/README.md](./backend/README.md) | Django API 服務完整文檔（8章節，含 Mermaid 架構圖、ER 圖、所有 API 端點） |
| **前端** | [frontend/README.md](./frontend/README.md) | React Web App 文檔（路由 / 狀態管理 / WebSocket Hook / 各頁面功能） |
| **ESP32 韌體** | [firmware_esp/README.md](./firmware_esp/README.md) | MicroPython 韌體文檔（AppManager / DeviceManager / 硬體接線 / 配置說明） |
| **ESP32-CAM 韌體** | [firmware_cam/README.md](./firmware_cam/README.md) | 攝影機韌體文檔（MJPEG 串流 / 自動配對 / 相機參數配置） |
| **API 規範** | [backend/Smart Pomodoro API.yaml](./backend/Smart%20Pomodoro%20API.yaml) | OpenAPI 3.0 完整 API 規範 |
| **開發規範** | [開發規範.md](./開發規範.md) | 全域開發規範（命名 / Docstring / 型別標注 / TODO Tags） |

### 其他文檔

| 文檔 | 路徑 |
|------|------|
| 專案提案書 | [docs/management/project_proposal.md](./docs/management/project_proposal.md) |
| 項目大綱 | [docs/management/project_outline.md](./docs/management/project_outline.md) |
| 功能分析 | [docs/requirements/feature_analysis.md](./docs/requirements/feature_analysis.md) |
| Django Channels 研究 | [docs/research/django_channels.md](./docs/research/django_channels.md) |
| UDP 設備發現 | [docs/research/udp_discovery.md](./docs/research/udp_discovery.md) |

---

## 🔧 ESP32 硬體接線速查

**ESP32 番茄鐘（LOLIN D32）：**

| 外設 | 腳位 | 說明 |
|------|------|------|
| OLED SSD1306 SCL | GPIO 22 | I2C 時鐘 |
| OLED SSD1306 SDA | GPIO 21 | I2C 數據 |
| TM1637 數碼管 CLK | GPIO 13 | 數碼管時鐘 |
| TM1637 數碼管 DIO | GPIO 4 | 數碼管數據 |
| 左按鍵 | GPIO 16 | PULL_UP，低電位觸發 |
| 右按鍵 | GPIO 17 | PULL_UP，低電位觸發 |
| RGB LED R | GPIO 25 | PWM，需 ~100Ω 限流電阻 |
| RGB LED G | GPIO 26 | PWM，需 ~100Ω 限流電阻 |
| RGB LED B | GPIO 27 | PWM，需 ~100Ω 限流電阻 |
| 蜂鳴器（無源） | GPIO 14 | PWM 驅動 |
| 電池電量 ADC | GPIO 35 | 僅輸入，ATTN_11DB |

> 完整接線說明：[firmware_esp/README.md → 引腳接線詳解](./firmware_esp/README.md#-引腳接線詳解-wiring-guide)

---

## 📊 開發進度

| 模塊 | 狀態 | 說明 |
|------|------|------|
| **後端核心** | ✅ 完成 | Django API v0.9.0，WebSocket、認證、統計、AI 整合 |
| **前端基礎** | ✅ 完成 | 認證 / 設備管理 / 計時器 WS / 統計 / 歷史編輯 |
| **前端進階** | ✅ 完成 | 專注星系（D3.js 力導向圖）、標籤共現視覺化 |
| **ESP32 韌體** | ✅ 完成 | AppManager / DeviceManager / 所有 App / 硬體驅動 |
| **ESP32-CAM 韌體** | ✅ 完成 | MJPEG 串流 / WS 心跳 / 自動配對 |
| **AI 視覺整合** | ✅ 完成 | Vision Worker 與 Channel Layer 整合，支援 NOFACE/SLEEP/YAWN 偵測 |
| **前端星系優化** | 🔄 規劃中 | 視覺降噪、物理引擎微調、硬體 LED 連動 |

---

## 👥 項目團隊

**負責人**：胡宇頡、俞沛辰、陳芷渝、林郁荃
