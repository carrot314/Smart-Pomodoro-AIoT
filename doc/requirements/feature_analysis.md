# 系統功能與組件映射分析 (Feature & Component Analysis)

本文檔旨在梳理系統核心功能及其涉及的軟硬體組件，為後續的 Use Case 重構與開發提供清晰的架構基礎。

## 1. 核心組件定義

在分析功能前，先定義系統涉及的實體與邏輯組件：

- **Front-End (FE)**: React 網頁儀表板 (用戶交互界面)
- **Back-End (BE)**: Django 服務器 (業務邏輯、API、數據庫)
- **AI Service (AI)**: MediaPipe 視覺服務 & Ollama LLM 服務 (運行於 RPi)
- **Edge Device (ESP32)**: 番茄鐘實體硬件 (計時、顯示、控制)
- **Vision Sensor (CAM)**: ESP32-CAM (影像採集)

---

## 2. 功能詳解 (Feature Details)

### A. 用戶管理與個性化 (User Management)

#### A1. 註冊與登入

- **描述**: 用戶建立帳號並進行身份驗證，確保數據隱私與個性化存檔。
- **涉及組件**: `Front-End`, `Back-End`, `Database`
- **數據流向**: User -> FE -> API -> BE -> DB

#### A2. 自定義專注計劃

- **描述**: 用戶可設定番茄鐘參數，包括專注時長、短休息時間、長休息時間與循環輪次。
- **涉及組件**: `Front-End`, `Back-End`, `Database`
- **數據流向**: User -> FE -> API -> DB

### B. 專注執行與監測 (Focus Execution)

本模組根據網絡與外設狀態分為兩種運行模式：

#### 情況 1: 基礎計時模式 (Standalone / Offline)

_此模式下，ESP32 及其外設獨立運作，不依賴後端或視覺模塊_

**B1-1. 本地啟動與控制**

- **描述**: 用戶通過實體按鈕控制番茄鐘的開始、暫停與重置。
- **涉及組件**: `ESP32` (MCU, Button, Buzzer)
- **數據流向**: User -> Button -> ESP32 Logic

**B1-2. 實時倒計時顯示**

- **描述**: 硬件屏幕獨立負責倒計時渲染，無網絡延遲。
- **涉及組件**: `ESP32` (Display)
- **數據流向**: ESP32 Logic -> Screen

#### 情況 2: 智能增強模式 (Connected & AI Enhanced)

_需連接 Django 後端並配置視訊模塊 (ESP32-CAM)_

**B2-1. 疲勞與離席偵測**

- **描述**: 利用視覺 AI 檢測用戶閉眼、打哈欠或離開座位，即時判斷專注狀態。
- **涉及組件**: `ESP32-CAM`, `AI Service` (RPi), `Back-End`
- **數據流向**: CAM -> Stream -> AI -> Result -> BE

**B2-2. 智能自動控制 (Auto-Pause/Resume)**

- **描述**: 系統根據 AI 判斷結果主動發送指令控制 ESP32 暫停或繼續計時。
- **涉及組件**: `Back-End`, `ESP32`
- **數據流向**: BE -> WebSocket -> ESP32

**B2-3. 多端狀態同步**

- **描述**: 實體按鈕的操作狀態即時同步至網頁端，反之亦然。
- **涉及組件**: `ESP32`, `Front-End`, `Back-End`
- **數據流向**: ESP32 <-> WebSocket <-> FE

### C. 數據回饋與分析 (Data & Insights)

#### C1. 時長統計

- **描述**: 統計並展示當日、週、月的專注總時長與趨勢。
- **涉及組件**: `Database`, `Back-End`, `Front-End`
- **數據流向**: DB -> BE -> API -> FE

#### C2. AI 學習建議

- **描述**: LLM 根據用戶的疲勞頻率與專注模式，生成文字版的改進建議。
- **涉及組件**: `Ollama (LLM)`, `Database`, `Back-End`, `Front-End`
- **數據流向**: DB -> BE -> Prompt -> LLM -> BE -> FE

#### C3. 實時狀態監控

- **描述**: 用戶可在網頁端查看當前設備是否在線及運行狀態 (Running/Paused/Idle)。
- **涉及組件**: `ESP32`, `Back-End`, `Front-End`
- **數據流向**: ESP32 -> WebSocket -> BE -> WS -> FE

### D. 系統維運 (System Operations)

#### D1. 設備自動發現

- **描述**: ESP32 上電後利用 UDP 廣播自動尋找服務器 IP，實現零配置聯網。
- **涉及組件**: `Back-End`, `ESP32`
- **觸發條件**: 設備冷啟動 (Power On)
- **數據流向**: BE (Broadcast) -> ESP32

#### D2. 離線同步

- **描述**: 當網絡中斷時，數據暫存於 ESP32 本地；連接恢復後自動隊列上傳。
- **涉及組件**: `ESP32`, `Back-End`, `Database`
- **觸發條件**: 網絡連接建立 (Connection Est.)
- **數據流向**: ESP32 (Flash) -> API -> BE

#### D3. 心跳維持

- **描述**: 保持設備與服務器的 WebSocket 長連接活性，即時更新在線狀態。
- **涉及組件**: `ESP32`, `Back-End`
- **數據流向**: ESP32 <-> Ping/Pong <-> BE

---

## 3. 組件交互圖示 (簡易版)

```mermaid
graph TD
    User((用戶))

    subgraph "前端應用 (Browser)"
        FE[React Dashboard]
    end

    subgraph "邊緣服務器 (Raspberry Pi)"
        BE[Django / Daphne]
        AI_V[MediaPipe Service]
        AI_L[Ollama LLM]
        DB[(Database)]
    end

    subgraph "IoT 終端 (Desk)"
        ESP[ESP32 Main]
        CAM[ESP32-CAM]
    end

    User -- "設定/查看" --> FE
    User -- "物理按鈕" --> ESP

    FE -- "REST / WS" --> BE
    ESP -- "WebSocket" --> BE
    CAM -- "MJPEG Stream" --> AI_V

    AI_V -- "疲勞信號" --> BE
    BE -- "控制指令" --> ESP
    BE -- "存取數據" --> DB
    BE -- "分析請求" --> AI_L
```
