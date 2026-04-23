# Smart Pomodoro 前端開發任務文檔

本文件基於 API 規範 (@frontend/docs/Smart_Pomodoro_API.yaml) 整理，旨在定義 React 前端項目的實作路徑。

## 一、 技術棧選擇 (Tech Stack)
- **框架**: React 18+ (TypeScript)
- **建構工具**: Vite
- **路由**: React Router v6
- **狀態管理**: Zustand (適合與 WebSocket 狀態同步)
- **資料獲取**: TanStack Query (React Query) v5
- **樣式**: Vanilla CSS / CSS Modules
- **圖標**: Lucide React

---

## 二、 開發階段劃分

### 第一階段：基礎設施與認證 (Infrastructure & Auth)
- [ ] **專案初始化**
  - 配置 TypeScript, ESLint, Prettier。
  - 建立文件夾結構 (`src/api`, `src/components`, `src/hooks`, `src/store`, `src/views`)。
- [ ] **API 封裝 (DRF + Knox)**
  - 實作「一處配置」的後端 API 根路徑 (BaseURL) 管理（支援透過環境變數 `.env` 或獨立的設定檔 `config.ts`/`config.json` 進行全局統一設定）。
  - 實作 Axios 實例，處理 `Authorization: Token <token>` Header。
  - **注意**: `X-Device-ID` 僅供邊緣設備使用，前端僅需處理用戶 Token。
  - 實作響應攔截器，處理 401 Unauthorized (清除 Token 並導向登入)。
- [ ] **認證功能**
  - [ ] 登入頁面：實作 `/accounts/login/`，支援 `id_or_email` 欄位。
  - [ ] 註冊頁面：實作 `/accounts/register/`。
  - [ ] 用戶資訊獲取：登入成功後儲存 `user_id`, `username`, `email` 等資訊。

### 第二階段：設備管理 (Device Management)
- [ ] **設備列表** (`/devices/`)
  - 顯示設備卡片：名稱、類型 (pomodoro/camera/other)、在線狀態 (`is_online`)。
- [ ] **設備配對流程 (WS)**
  - [ ] 廣播控制：透過 `/devices/broadcast/` (POST) 控制啟動/停止 UDP 監聽。
  - [ ] WebSocket 監聽：連結 `ws://{{host}}/devices/ws/pairing/`。
  - [ ] 自動列出發現的設備 (`ip`, `chip_id`, `device_type`)。
  - [ ] 設備註冊：點擊「綁定」呼叫 `POST /devices/` 提交 `id` (chip_id) 與 `device_name`。
- [ ] **設備編輯與刪除**
  - 修改名稱、啟用/停用、移除設備。

### 第三階段：番茄鐘核心 (Pomodoro Core - WebSocket)
- [ ] **即時控制面板 (Timer Dashboard)**
  - [ ] WebSocket 連結：`ws://{{host}}/pomodoros/ws/timer/`。
  - [ ] **啟動 (Start)**: 發送 `{"action": "start", "device": "...", "camera": "...", "context": {...}}`。
    - `context` 包含 `target_count`, `learning_t`, `short_rest_t`, `long_rest_t`, `long_rest_interval`。
  - [ ] **狀態監控 (Status)**: 每秒接收 `type: status` 的推送。
    - 解析 `state` (IDLE/WORK/PAUSE) 與 `sub_state` (LEARNING/REST)。
    - 解析 `countdown` (剩餘秒數) 與 `current_count` (當前輪次)。
  - [ ] **互動控制**:
    - 暫停: `{"action": "pause", "msg": "..."}`。
    - 恢復: `{"action": "resume"}`。
    - 停止: `{"action": "stop", "msg": "..."}`。
- [ ] **AI 視覺事件處理**
  - 監聽 `status` 中的 `ai_event` (Sleeping, No_Face, Normal)。
  - 當發生 `Sleeping` 或 `No_Face` 時，顯示 UI 警告與自動暫停狀態。
- [ ] **計時器 UI 實作**
  - 支援倒計時動畫、當前階段標籤 (學習中/休息中)、完成輪次進度。

### 第四階段：數據統計與紀錄 (Statistics & History)
- [ ] **生涯統計** (`/pomodoros/streak/`)
  - 顯示總專注分鐘、連續天數、歷史最高紀錄。
- [ ] **趨勢摘要** (`/pomodoros/summary/`)
  - 顯示指定日期的完成數與總時長。
- [ ] **專注熱力圖** (`/pomodoros/heatmap/`)
  - 呼叫 `/pomodoros/heatmap/` 獲取當月每日數據。
  - 繪製熱力圖 (或長條圖) 展現專注分佈。
- [ ] **歷史清單與詳情**
  - [ ] 列表頁：分頁獲取 `/pomodoros/`，支援標籤與日期過濾。
  - [ ] 詳情頁：展示語義化的 `history` 列表 (start_time, end_time, state, duration, note)。
  - [ ] 編輯筆記：透過 PATCH 修改單筆紀錄的 `note` 或 `tags`。

### 第五階段：標籤與優化 (Tags & Polish)
- [ ] **標籤管理**
  - CRUD 標籤清單 `/pomodoros/tags/`。
- [ ] **全局 UI 優化**
  - 斷線重連機制：WebSocket 斷開時顯示重連中提示。
  - 響應式設計：適配手機與平板。

---

## 三、 核心數據結構參考 (Zustand Stores)

### Auth Store
```typescript
interface AuthState {
  token: string | null;
  user: {
    user_id: string;
    username: string;
    email: string;
  } | null;
}
```

### Timer Store (WS 同步)
```typescript
interface TimerStatus {
  state: 'IDLE' | 'WORK' | 'PAUSE';
  sub_state: 'LEARNING' | 'REST' | null;
  countdown: number;
  current_count: number;
  target_count: number;
  ai_event: string | null;
  history: any[];
}
```

---

## 四、 路由規劃
- `/login` - 登入
- `/register` - 註冊
- `/` - 儀表板 (Dashboard)
- `/timer` - 番茄鐘專注模式 (計時器控制)
- `/devices` - 設備管理與配對掃描
- `/history` - 歷史紀錄清單
- `/history/:id` - 紀錄詳情與編輯
- `/settings` - 用戶設定與標籤管理
