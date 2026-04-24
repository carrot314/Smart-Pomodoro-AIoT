# Smart Pomodoro — 前端開發文檔

> **版本**：v0.0.0（開發中）  
> **技術棧**：React 19 + TypeScript + Vite + Zustand + TailwindCSS  
> **最後更新**：2026-04-24

---

## 目錄

1. [項目概覽](#1-項目概覽)
2. [技術棧](#2-技術棧)
3. [系統架構](#3-系統架構)
4. [目錄結構](#4-目錄結構)
5. [路由設計](#5-路由設計)
6. [狀態管理](#6-狀態管理)
7. [API 通信層](#7-api-通信層)
8. [WebSocket 即時通信](#8-websocket-即時通信)
9. [核心頁面功能](#9-核心頁面功能)
10. [佈局與導航](#10-佈局與導航)
11. [環境配置與安裝](#11-環境配置與安裝)
12. [安全性說明](#12-安全性說明)
13. [開發進度](#13-開發進度)

---

## 1. 項目概覽

**Smart Pomodoro 前端**是一套基於 AIoT 的番茄鐘 Web 應用，與 Django 後端及 ESP32 固件協同運作。主要功能如下：

- 🕐 **即時計時器**：透過 WebSocket 與後端同步番茄鐘狀態，支援 AI 視覺事件觸發
- 📊 **數據分析**：熱力圖、生涯統計、歷史紀錄分頁列表
- 🌌 **專注星系**：基於 D3.js 的力導向圖，視覺化標籤關聯與專注軌跡
- 📱 **設備管理**：ESP32 硬體設備的配對、狀態監控與 UDP 廣播控制
- 👤 **個人設定**：用戶資料管理與頭像上傳

---

## 2. 技術棧

| 類別 | 套件 | 版本 |
|------|------|------|
| **框架** | React | ^19.2.5 |
| **語言** | TypeScript | ~6.0.2 |
| **建構工具** | Vite | ^8.0.9 |
| **路由** | React Router DOM | ^7.14.2 |
| **狀態管理** | Zustand | ^5.0.12 |
| **HTTP 客戶端** | Axios | ^1.15.2 |
| **資料視覺化** | D3.js | ^7.9.0 |
| **圖標庫** | Lucide React | ^1.8.0 |
| **CSS 框架** | TailwindCSS | ^3.4.19 |
| **Linting** | ESLint + TypeScript ESLint | ^9.39.4 |

---

## 3. 系統架構

### 3.1 C4 Context 圖（系統層）

```mermaid
C4Context
    title Smart Pomodoro — 系統上下文圖

    Person(user, "使用者", "透過瀏覽器操作 Web App")
    
    System(frontend, "Smart Pomodoro 前端", "React SPA，提供番茄鐘管理、數據分析等 Web UI")
    System_Ext(backend, "Smart Pomodoro 後端", "Django + Channels，提供 REST API 與 WebSocket")
    System_Ext(esp32, "ESP32 設備", "硬體番茄鐘裝置，透過 WebSocket 回傳狀態")

    Rel(user, frontend, "使用", "HTTPS/WSS")
    Rel(frontend, backend, "REST API / WebSocket", "HTTP/WS")
    Rel(esp32, backend, "設備狀態推送", "WebSocket")
    Rel(backend, frontend, "狀態廣播", "WebSocket Push")
```

### 3.2 前端模塊架構圖

```mermaid
graph TD
    subgraph Browser["瀏覽器 (React SPA)"]
        App["App.tsx<br/>路由入口"]

        subgraph Auth["認證路由"]
            Login["LoginScreen"]
            Register["RegisterScreen"]
        end

        subgraph Dashboard["儀表板路由 (需認證)"]
            Layout["DashboardLayout<br/>側欄導航"]
            Timer["TimerScreen<br/>計時器"]
            Stats["StatsScreen<br/>數據統計"]
            HistEdit["HistoryEditScreen<br/>歷史紀錄編輯"]
            Galaxy["FocusGalaxy<br/>專注星系"]
            Devices["DevicesScreen<br/>設備管理"]
            Profile["ProfileScreen<br/>個人設定"]
        end

        subgraph Store["狀態管理 (Zustand)"]
            AuthStore["authStore<br/>Token + 用戶資訊"]
            TimerStore["timerStore<br/>計時器狀態"]
        end

        subgraph ApiLayer["API 通信層"]
            AxiosInst["axios.ts<br/>HTTP 客戶端（含攔截器）"]
            AuthApi["auth.ts"]
            PomodoroApi["pomodoros.ts"]
            DeviceApi["devices.ts"]
            TagApi["tags.ts"]
            UserApi["users.ts"]
        end

        subgraph Hooks["自定義 Hooks"]
            TimerSocket["useTimerSocket<br/>WebSocket 管理"]
        end
    end

    App --> Auth
    App --> Dashboard
    Layout --> Timer & Stats & HistEdit & Galaxy & Devices & Profile
    TimerSocket --> TimerStore
    ApiLayer --> Store
```

### 3.3 WebSocket 通訊序列圖

```mermaid
sequenceDiagram
    participant U as 使用者（Browser）
    participant WS as useTimerSocket Hook
    participant BE as Django Channels Backend
    participant ESP as ESP32 裝置

    U->>WS: 進入 TimerScreen（useEffect mount）
    WS->>BE: WS 連線：/pomodoros/ws/timer/?token=<Knox Token>
    BE-->>WS: 連線成功（onopen）
    WS->>TimerStore: setConnected(true)

    U->>WS: 點擊「開始」sendAction("start")
    WS->>BE: {"action": "start", ...payload}
    BE-->>WS: {"status": {...}, "pomodoro_id": 123}
    WS->>TimerStore: setStatus()

    ESP->>BE: 推送 AI 視覺事件
    BE-->>WS: {"ai_event": "DISTRACTED"}
    WS->>TimerStore: setStatus({ai_event: "DISTRACTED"})

    Note over WS,BE: 若連線異常斷開（非 code 1000）
    WS->>WS: setTimeout 3000ms → reconnect()

    U->>WS: 離開 TimerScreen（useEffect cleanup）
    WS->>BE: ws.close(1000)
    WS->>TimerStore: reset()
```

---

## 4. 目錄結構

```
frontend/
├── docs/                        # 開發文檔
│   ├── DEVELOPMENT_PLAN.md      # 開發任務計劃
│   └── Smart Pomodoro API.yaml  # OpenAPI 3.0 規範
├── public/                      # 靜態資源
├── src/
│   ├── api/                     # API 通信模塊
│   │   ├── axios.ts             # Axios 實例 + 攔截器
│   │   ├── auth.ts              # 認證（登入/登出）
│   │   ├── pomodoros.ts         # 番茄鐘記錄 + 統計
│   │   ├── devices.ts           # 設備管理
│   │   ├── tags.ts              # 標籤管理
│   │   ├── users.ts             # 用戶資料
│   │   └── files.ts             # 檔案上傳
│   ├── assets/                  # 靜態資源（圖片等）
│   ├── hooks/
│   │   └── useTimerSocket.ts    # 計時器 WebSocket Hook
│   ├── layouts/
│   │   └── DashboardLayout.tsx  # 主儀表板佈局（側欄導航）
│   ├── store/
│   │   ├── authStore.ts         # 認證狀態（含 persist）
│   │   └── timerStore.ts        # 計時器即時狀態
│   ├── views/
│   │   ├── LoginScreen.tsx      # 登入頁
│   │   ├── RegisterScreen.tsx   # 註冊頁
│   │   ├── TimerScreen.tsx      # 番茄鐘計時器（主頁）
│   │   ├── StatsScreen.tsx      # 數據統計
│   │   ├── HistoryEditScreen.tsx # 歷史紀錄詳情編輯
│   │   ├── FocusGalaxy.tsx      # 專注星系（D3 視覺化）
│   │   ├── DevicesScreen.tsx    # 設備管理
│   │   └── ProfileScreen.tsx    # 個人設定
│   ├── App.tsx                  # 路由配置入口
│   ├── config.ts                # 全局配置（API Base URL）
│   ├── main.tsx                 # 應用程式入口
│   ├── index.css                # 全局樣式
│   └── mockData.ts              # 開發測試用 Mock 數據
├── index.html                   # HTML 入口
├── vite.config.ts               # Vite 建構配置
├── tailwind.config.js           # TailwindCSS 配置
├── tsconfig.json                # TypeScript 配置
└── package.json                 # 依賴與腳本
```

---

## 5. 路由設計

認證狀態決定路由分組：

```mermaid
flowchart LR
    subgraph Unauth["未認證"]
        A["*（任意路徑）→ /login"]
        B["/register"]
    end

    subgraph Authed["已認證（DashboardLayout 包裹）"]
        C["/ → redirect /timer"]
        D["/timer"]
        E["/stats"]
        F["/stats/:id"]
        G["/galaxy"]
        H["/devices"]
        I["/profile"]
        J["*（未知路徑）→ /timer"]
    end
```

| 路徑 | 組件 | 說明 |
|------|------|------|
| `/login` | `LoginScreen` | 登入（未認證預設頁） |
| `/register` | `RegisterScreen` | 用戶註冊 |
| `/timer` | `TimerScreen` | 番茄鐘計時（需認證後預設頁） |
| `/stats` | `StatsScreen` | 生涯統計 + 熱力圖 + 歷史列表 |
| `/stats/:id` | `HistoryEditScreen` | 單條番茄鐘紀錄詳情與編輯 |
| `/galaxy` | `FocusGalaxy` | D3 力導向專注星系視覺化 |
| `/devices` | `DevicesScreen` | ESP32 設備配對與管理 |
| `/profile` | `ProfileScreen` | 個人資料編輯 |

---

## 6. 狀態管理

項目使用 **Zustand** 管理全局狀態，分為兩個 Store：

### 6.1 authStore

> 使用 `zustand/middleware` 的 `persist`，將 Token 持久化至 `localStorage`（key: `auth-storage`）

```typescript
interface User {
  user_id: string;
  username: string;
  email: string;
}

interface AuthState {
  token: string | null;   // Knox Token
  user: User | null;
  login: (token: string, user: User) => void;
  logout: () => void;
}
```

### 6.2 timerStore

> 不持久化，僅保存 WebSocket 即時同步的計時器狀態

```typescript
interface TimerStatus {
  state: 'IDLE' | 'WORK' | 'PAUSE';
  sub_state: 'LEARNING' | 'REST' | null;
  rest_type: 'SHORT_REST' | 'LONG_REST' | null;
  countdown: number;           // 剩餘秒數
  current_count: number;       // 當前第幾個番茄
  target_count: number;        // 目標番茄數（預設 4）
  ai_event?: string | null;    // AI 視覺事件代碼
  pomodoro_id?: number | null; // 當前番茄鐘紀錄 ID
}
```

**初始值**：`state: 'IDLE'`, `countdown: 1500`（25分鐘）, `target_count: 4`

---

## 7. API 通信層

### 7.1 Axios 實例配置

- **Base URL**：`VITE_API_BASE_URL`（環境變數），預設 `http://pi5-for-carrot:8080`
- **請求攔截器**：自動從 `authStore` 取得 Token，附加 `Authorization: Token <token>` Header
- **響應攔截器**：捕獲 HTTP `401` 自動呼叫 `logout()`，強制返回登入頁

### 7.2 各 API 模塊

| 文件 | Endpoints | 說明 |
|------|-----------|------|
| `auth.ts` | `POST /accounts/login/`<br/>`POST /accounts/logout/` | 登入取得 Knox Token、登出 |
| `users.ts` | `POST /accounts/register/`<br/>`GET/PUT/DELETE /accounts/users/{id}/`<br/>`GET /accounts/users/check/{id}/` | 用戶 CRUD |
| `pomodoros.ts` | `GET /pomodoros/`<br/>`GET /pomodoros/{id}/`<br/>`GET /pomodoros/streak/`<br/>`GET /pomodoros/summary/`<br/>`GET /pomodoros/heatmap/`<br/>`POST /pomodoros/rebuild-stats/` | 番茄鐘歷史、統計、熱力圖 |
| `tags.ts` | `GET /pomodoros/tags/`<br/>`POST /pomodoros/tags/`<br/>`DELETE /pomodoros/tags/{id}/` | 標籤 CRUD（支援模糊搜尋） |
| `devices.ts` | `GET/POST /devices/`<br/>`GET/PATCH/DELETE /devices/{id}/`<br/>`GET/POST /devices/broadcast/` | 設備管理 + UDP 廣播控制 |
| `files.ts` | （待確認） | 檔案上傳 |

### 7.3 核心數據介面定義

```typescript
// 番茄鐘歷史紀錄
interface PomodoroRecord {
  id: number;
  start_time: string;         // ISO 8601
  end_time: string | null;
  summary: string;
  is_completed: boolean;
  tags: { id: number; name: string }[] | string[];
  duration: number;           // 單位：秒
  history: any[];             // 操作歷史日誌（含 state, start_time, duration, note）
}

// 設備資訊
interface Device {
  id: string;                  // ESP32 Chip ID
  device_name: string;
  device_type: 'pomodoro' | 'camera' | 'other';
  owner: string;
  is_active: boolean;
  is_online: boolean;
  last_seen: string;
  key?: string;               // 設備金鑰（首次配對時返回，僅顯示一次）
}

// 生涯統計
interface StreakStats {
  total_focus_minutes: number;
  current_streak: number;     // 當前連續天數
  longest_streak: number;     // 最長連續天數
  last_completed_date: string | null;
}

// 標籤共現統計（FocusGalaxy）
interface TagStats {
  id: number;
  name: string;
  occurrence_count: number;   // 累計出現次數（決定星球大小）
  completed_count: number;    // 完成次數（決定星球顏色）
  top_cooccurrences: {        // 同步出現最多的相關標籤
    tag_id: number;
    tag_name: string;
    count: number;
  }[];
}

// 圖片上傳回應
interface ImageUploadResponse {
  images_urls: string[];      // 圖片 URL 列表
  images_pk: number[];        // 圖片主鍵列表（用於關聯用戶頭像）
}
```

---

## 8. WebSocket 即時通信

### 8.1 Hook：`useTimerSocket`

**位置**：`src/hooks/useTimerSocket.ts`

**連線邏輯：**
- 連線 URL：`ws://<host>/pomodoros/ws/timer/?token=<Knox Token>`
- URL 由 `API_BASE_URL` 替換 `http` → `ws` 後端組合
- 認證方式：Token 以 Query String 傳遞（符合後端 `KnoxTokenAuthMiddleware`）

**重連機制：**
- 若 WebSocket 以非 `1000`（正常關閉）代碼斷開，3 秒後自動重連
- 組件卸載時以 `code 1000` 正常關閉並清空重連計時器

**訊息處理：**

| 接收欄位 | 行為 |
|---------|------|
| `data.type === 'error'` | 顯示 `alert()` 彈窗錯誤 |
| `data.status` | 呼叫 `setStatus(data.status)` 更新計時器狀態 |
| `data.ai_event` | 呼叫 `setStatus({ ai_event })` |
| `data.pomodoro_id` | 呼叫 `setStatus({ pomodoro_id })` |

**發送動作：**
```typescript
// 對外暴露 sendAction
sendAction(action: string, payload?: any)
// 範例：
sendAction("start", { task_name: "深度工作", duration: 1500 })
```

若 WebSocket 仍在 `CONNECTING` 狀態，會延遲 500ms 補發。

---

## 9. 核心頁面功能

### 9.1 LoginScreen（登入）

- 表單：帳號（user_id 或 Email）+ 密碼
- 調用 `authApi.login()` → 接收 `{ token, user }` → 存入 `authStore`（持久化至 localStorage）→ React Router 自動跳轉 `/timer`
- 錯誤顯示：`non_field_errors` / `error` 欄位支援後端格式化錯誤訊息
- 提供「前往註冊」連結至 `/register`

### 9.2 RegisterScreen（註冊）

- 表單：用戶名 + Email + 密碼（待確認詳細欄位）
- 調用 `usersApi.register()`

---

### 9.3 TimerScreen（計時器） ⭐

計時器頁面是核心功能，透過 WebSocket 與後端實時同步狀態。

#### 計時器狀態機

```mermaid
stateDiagram-v2
    [*] --> IDLE : 頁面載入
    IDLE --> WORK : sendAction("start")
    WORK --> PAUSE : sendAction("pause")
    WORK --> PAUSE : AI 事件觸發（自動暫停）
    PAUSE --> WORK : sendAction("resume")
    WORK --> IDLE : sendAction("stop") + 確認
    PAUSE --> IDLE : sendAction("stop") + 確認
    WORK --> [*] : 番茄完成（後端推送）

    note right of WORK
        sub_state: LEARNING | REST
        rest_type: SHORT_REST | LONG_REST
    end note
```

#### UI 狀態對應表

| 狀態 | 顏色主題 | 顯示文字 |
|------|---------|----------|
| `IDLE` | 石板灰（bg-white）| 準備開始 |
| `WORK` / `LEARNING` | 靛藍（bg-indigo-50）| 專注學習中 |
| `PAUSE` | 琥珀（bg-amber-50）| 暫停中 |
| `REST` | 翠綠（bg-emerald-200）| 短休息中 / 長休息中 |

#### 啟動參數（`sendAction('start', context)`）

```typescript
{
  device: selectedDevice | null,   // 番茄鐘設備 ID（可選）
  camera: selectedCamera | null,   // AI 攝影機設備 ID（可選）
  context: {
    target_count: 4,               // 目標輪次
    learning_t: 25,                // 專注時長（分鐘）
    short_rest_t: 5,               // 短休息時長（分鐘）
    long_rest_t: 15,               // 長休息時長（分鐘）
    long_rest_interval: 4          // 多少輪後長休息
  }
}
```

#### 設定面板（Modal）

開始前可點擊「設定」開啟設定面板，即時修改所有時長參數。修改`learning_t`時同步更新計時器顯示的初始倒計時。

#### AI 視覺介入

當 `status.ai_event` 非 `null` 且非 `'Normal'` 時，頁面頂部顯示橘色警告橫幅：
> AI 視覺介入：偵測到 **{ai_event}**，已自動暫停計時。

#### 終止確認 Modal

點擊「STOP」按鈕先彈出確認對話框，避免誤觸。確認後：
1. `sendAction('stop')`
2. 本地 `reset()` 清空計時器狀態
3. 將 `countdown` 重設為當前 `learning_t * 60`

---

### 9.4 StatsScreen（數據統計）

#### 資料載入策略

- `useEffect([], fetchStreakData)` → 生涯統計（掛載時自動呼叫 `rebuildStats()` 後再抓取）
- `useEffect([page, dateFilter], fetchHistoryList)` → 歷史清單（每次篩選或翻頁都重新載入）
- `useEffect([viewDate], fetchHeatmap)` → 熱力圖（月份變動時載入）

#### 生涯統計卡片（三個）

| 卡片 | API 欄位 | 單位 |
|------|---------|------|
| 總專注時間 | `total_focus_minutes / 60` | 小時 |
| 當前連續天數 | `current_streak` | 天 |
| 最高連續紀錄 | `longest_streak` | 天 |

#### 月度熱力圖

熱力圖格子色階邏輯：

| 分鐘數 | 顏色 |
|--------|------|
| `=== 0` | `bg-slate-200/50`（灰色）|
| `< 25` | `bg-indigo-200`（淡藍）|
| `< 100` | `bg-indigo-400`（中藍）|
| `< 200` | `bg-indigo-600`（深藍）|
| `>= 200` | `bg-indigo-800`（深靛藍）|

今日格子有 `ring-amber-400` 邊框高亮，Hover 時顯示 Tooltip 提示分鐘數。

#### 歷史紀錄篩選

| 篩選器 | 邏輯 |
|--------|------|
| `today` | 今日（無 `start_time_after` 參數）⚠️ 待確認 |
| `week` | `start_time_after = 今日 - 7天` |
| `month` | `start_time_after = 今日 - 1個月` |
| `all` | 無日期限制 |

列表每頁 10 筆，按 `-id`（新至舊）排序，支援省略符號分頁（智慧分頁邏輯）。

#### 標籤顏色

標籤顏色由標籤名稱進行 **Hash 計算** 後取餘數映射至 6 種顏色（blue / purple / pink / indigo / cyan / emerald），確保同一標籤顏色一致。

---

### 9.5 HistoryEditScreen（歷史紀錄詳情與編輯）

路由：`/stats/:id`

#### 版面佈局（lg 斷點三欄格局）

```
┌──────────────────────────────────────────┐
│  [返回] [CANCEL] [SAVE]                  │
├────────────────┬─────────────────────────┤
│  Basic Info    │  Session Summary        │
│  ─── (1/3) ── │  ── (2/3) ─────────────│
│  • Session ID  │  Textarea               │
│  • Status      │                         │
│  • Tags        ├─────────────────────────┤
│    (搜尋框)    │  Event Timeline         │
│                │  (操作歷史時間軸)        │
└────────────────┴─────────────────────────┘
```

#### 標籤搜尋系統（300ms 防抖）

```mermaid
sequenceDiagram
    participant U as 使用者
    participant C as 組件
    participant API as tagsApi

    U->>C: 輸入標籤文字
    Note over C: 防抖 300ms
    C->>API: list(input, page_size=100)
    API-->>C: 返回匹配標籤列表
    C->>C: 過濾已添加的標籤
    C-->>U: 顯示建議下拉選單

    U->>C: 點擊建議 or 按 Enter
    C->>C: addTag(name) 加入 formData.tags
    Note over C: 清空輸入框並關閉下拉
```

- **Backspace** 鍵：輸入框為空時刪除最後一個標籤
- **點擊外部**：使用 `mousedown` 事件監聽關閉建議框

#### 操作歷史時間軸（Event Timeline）

- 每個歷史項目顯示：開始時間、狀態（WORK/REST）、持續時間
- 提供可編輯 `note` 欄位，用於添加個人筆記
- 儲存時以 `PATCH /pomodoros/{id}/` 一次提交所有修改

---

### 9.6 FocusGalaxy（專注星系） 🌌

#### D3 力導向圖技術規格

| 組件 | D3 模塊 | 說明 |
|------|---------|------|
| 布局引擎 | `d3.forceSimulation` | 多力組合模擬 |
| 連結力 | `d3.forceLink` | 依共現次數設定邊長（行動端 60px / 桌面端 100px）|
| 排斥力 | `d3.forceManyBody` | 行動端 -150 / 桌面端 -400 |
| 向心力 | `d3.forceCenter` + `forceX/Y` | 防止孤立節點漂移（強度 0.05~0.08）|
| 防碰撞 | `d3.forceCollide` | 基於節點半徑 + padding |
| 縮放 | `d3.zoom` | 縮放範圍 `[0.1, 8]` |
| 拖曳 | `d3.drag` | 支援節點拖曳排列 |

#### 節點視覺映射

| 視覺屬性 | 映射規則 |
|---------|----------|
| **半徑** | `√occurrence_count × growth + base`（行動端/桌面端不同）|
| **顏色** | 完成率 ≥ 0.8 → 翠綠; ≥ 0.5 → 靛藍; < 0.5 → 琥珀 |
| **邊寬度** | `√co-occurrence count × 2` |
| **邊顏色** | 依共現次數四擋（indigo 400/500/600/800）|

#### 點擊聚焦動畫

點擊星球後：
1. D3 以 1 秒 `easeExpInOut` 動畫縮放至目標節點（放大 3x 並置中）
2. 300ms 延遲後顯示右側數據面板（星系輕微背景模糊）
3. 「返回星系」按鈕重置縮放並清除選中狀態

#### 環形成功率組件（`SuccessRateRing`）

純 SVG 環形進度條（`strokeDasharray` / `strokeDashoffset`），顯示 `completed_count / occurrence_count` 百分比，帶 1 秒 CSS 動畫過渡。

#### 數據源

- API：`GET /pomodoros/tags/stats/`（動態導入 `axios` 實例）
- 返回所有標籤的統計及共現關聯列表

---

### 9.7 DevicesScreen（設備管理）

#### 設備列表

- 頁面載入時並行呼叫 `fetchDevices(true)` 和 `fetchBroadcastStatus()`
- 每 **20 秒**靜默自動刷新（不顯示 Loading 動畫），反映最新在線狀態
- 設備卡片依類型顯示不同圖示（`pomodoro` → `Clock`; `camera` → `Camera`）
- 在線狀態以綠色/灰色圓點標示，顯示「最後活動」時間

#### 伺服器廣播控制

```
後端 UDP 廣播 ──── ESP32 接收到廣播後主動連線配對 WS ──→ 前端
    ↑
「伺服器廣播」開關（Toggle） → POST /devices/broadcast/ {action: 'start'|'stop'}
```

廣播需手動開啟，配對完成後可關閉以節省資源。

#### 設備配對精靈（WebSocket 流程）

```mermaid
sequenceDiagram
    participant U as 使用者
    participant FE as PairingModal (WS Client)
    participant BE as 後端 WS /devices/ws/pairing/
    participant ESP as ESP32 設備

    Note over U,BE: 前置：需先開啟伺服器廣播
    
    U->>FE: 點擊「配對掃描」
    FE->>BE: WS 連線（無需 Token）
    BE-->>FE: 連線成功

    Note over ESP,BE: ESP32 收到 UDP 廣播後
    ESP->>BE: 上報設備資訊 {chip_id, type, ip}
    BE-->>FE: onmessage 推送設備資訊
    FE->>FE: 去重後加入 discoveredDevices 列表

    U->>FE: 選擇設備並輸入名稱
    FE->>BE: POST /devices/ {id, device_name, device_type}
    BE-->>FE: 返回 {key: "SECRET_KEY"}
    FE->>U: 顯示設備金鑰（僅此一次）
    Note over U: 將 KEY 燒錄至 ESP32
```

**配對精靈三步驟狀態**：
- `SCANNING` → 等待設備廣播發現
- `FOUND` → 選擇設備，輸入名稱確認  
- `SUCCESS` → 顯示一次性 Device Secret Key

#### 設備設定 Modal

可修改的欄位：
- `device_name`：設備名稱
- `is_active`：啟用狀態（停用後設備無法上傳紀錄）

---

### 9.8 ProfileScreen（個人設定）

#### 功能清單

| 功能 | 實作方式 |
|------|----------|
| **顯示個人資料** | `GET /accounts/users/{user_id}/` |
| **頭像點擊上傳** | 點擊頭像區域觸發隱藏 `<input type="file">`，支援所有圖片格式 |
| **頭像上傳流程** | `POST /filesmanage/images/` 取得 `images_pk[0]` → `PUT /accounts/users/{id}/` 帶入 `profile_picture_id` |
| **編輯個人資料** | 行內編輯（用戶名 + Email + 可選更新密碼）|
| **儲存** | `PUT /accounts/users/{id}/`（密碼欄位留空時不送出）|
| **管理員標示** | `is_staff = true` 時顯示「管理員」徽章 |
| **預設時長設定** | UI 存在但僅為本地 `defaultValue`，⚠️ 未接入 API 持久化 |
| **帳號刪除** | 確認對話框 → `DELETE /accounts/users/{id}/` → 自動登出 |

---

## 10. 佈局與導航

### DashboardLayout 功能

- **響應式側欄**：桌面端固定顯示，行動端以 Drawer + 半透明遮罩展示
- **行動端頂部 Header**：Fixed 定位，不擠壓主內容區（主內容預留 `pt-16`）
- **導航鎖定機制**：
  - 當計時器 `state !== 'IDLE'` 時，`isLocked = true`
  - 鎖定時，非當前頁面的導航項目顯示鎖頭圖示並禁用點擊
  - 鎖定時，登出按鈕禁用（防止計時中離開）
  - 頁面左上角顯示橘色「🔒 LOCKED」徽章

### 導航項目

| 圖示 | 標籤 | 路徑 |
|------|------|------|
| `Clock` | 計時器 | `/timer` |
| `BarChart2` | 數據分析 | `/stats` |
| `Orbit` | 專注星系 | `/galaxy` |
| `MonitorSmartphone` | 設備管理 | `/devices` |
| `User` | 個人設定 | `/profile` |

---

## 11. 環境配置與安裝

### 環境要求

- Node.js ≥ 18
- npm ≥ 9

### 快速開始

```bash
# 安裝依賴
cd frontend
npm install

# 設定環境變數（可選）
echo "VITE_API_BASE_URL=http://your-backend-host:8080" > .env.local

# 啟動開發伺服器
npm run dev

# 建構生產版本
npm run build

# 預覽生產建構
npm run preview
```

### 環境變數

| 變數名 | 預設值 | 說明 |
|--------|--------|------|
| `VITE_API_BASE_URL` | `http://pi5-for-carrot:8080` | 後端 API 根路徑，WebSocket 地址由此衍生 |

> **注意**：WebSocket URL 由 `API_BASE_URL` 自動將 `http` 替換為 `ws` 得到，無需額外配置。

---

## 12. 安全性說明

| 項目 | 狀態 | 說明 |
|------|------|------|
| **依賴安全** | ✅ 無漏洞 | `npm audit` 0 vulnerabilities |
| **敏感憑證** | ✅ 安全 | 無 Hardcoded 憑證，透過環境變數管理 |
| **認證機制** | ⚠️ 可接受 | Knox Token 存於 `localStorage`，有 XSS 風險 |
| **Linting** | ⚠️ 技術債 | 部分 `useEffect` 中 `async const` 宣告順序警告 |

> **關於 Token 儲存**：目前使用 `localStorage`（透過 Zustand persist），可能遭受 XSS 攻擊。若未來資安要求提高，建議改用 `HttpOnly Cookie`。React 的自動 Escape 機制可抵禦基本 XSS 攻擊。

---

## 13. 開發進度

| 階段 | 內容 | 狀態 |
|------|------|------|
| 第一階段 | 基礎設施與認證（Axios + Knox Token + 登入/註冊） | ✅ 完成 |
| 第二階段 | 設備管理（設備清單、PATCH、UDP 廣播、WebSocket 配對） | ✅ 完成 |
| 第三階段 | 番茄鐘核心（WebSocket 狀態同步、AI 事件、UI 鎖定） | ✅ 完成 |
| 第四階段 | 數據分析基礎（生涯統計、熱力圖、歷史分頁） | ✅ 完成 |
| 第五階段 | 紀錄詳情編輯（編輯頁、時間軸筆記、標籤建議） | ✅ 完成 |
| 第六階段 | 專注星系基礎（D3 力導向、HUD、縮放交互、環形指標） | ✅ 完成 |
| **下一階段** | 專注星系優化（視覺降噪、物理引擎微調、硬體連動） | 🔄 規劃中 |

---

---

## 14. 已知問題與技術債

| 類型 | 問題說明 | 影響 |
|------|---------|------|
| **ESLint 警告** | `useEffect` 中 `async const` 宣告順序問題，應改為 `async function` 宣告式 | 不影響運行，屬技術債 |
| **ProfileScreen** | 「預設番茄鐘時長」設定僅為本地 `defaultValue`，無 API 持久化 | 重新整理後設定遺失 |
| **StatsScreen** | `'today'` 篩選未傳遞任何日期參數，行為可能非預期（等同無篩選） | 輕微邏輯問題 |
| **Token 儲存** | Knox Token 存於 `localStorage`，存在 XSS 風險 | 建議未來改用 `HttpOnly Cookie` |
| **FocusGalaxy API** | 動態 `import('../api/axios')` 而非靜態 import，略為不規範 | 可讀性問題 |
| **any 型別** | 多處使用 `any`（如 `history: any[]`）| TypeScript 嚴謹度不足 |

---

## 15. 相關文檔

| 文檔 | 路徑 | 說明 |
|------|------|------|
| API 規範 | [Smart Pomodoro API.yaml](./docs/Smart%20Pomodoro%20API.yaml) | OpenAPI 3.0 完整 API 規範 |
| 開發計劃 | [DEVELOPMENT_PLAN.md](./docs/DEVELOPMENT_PLAN.md) | 功能開發階段與安全審查紀錄 |
| 後端 README | [backend/README.md](../backend/README.md) | Django 後端架構與部署說明 |
| 硬體固件 | [firmware_esp/README.md](../firmware_esp/README.md) | ESP32 MicroPython 固件文檔 |
| 整體項目 | [README.md](../README.md) | 項目頂層索引文檔 |
