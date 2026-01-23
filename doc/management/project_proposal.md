# 項目開題報告：基於邊緣計算與 AI 視覺的智能番茄鐘系統

**項目名稱：** 智慧番茄鐘
**項目負責人：** [胡宇頡,俞沛辰,陳芷渝]
**日期：** 2026 年 1 月 18 日

---

## 1. 項目背景與動機

在當前的學習與工作環境中，"番茄工作法"（Pomodoro Technique）是一種被廣泛驗證的時間管理方法。然而，傳統的物理番茄鐘缺乏數據記錄功能，而純軟件番茄鐘則容易受到手機其他 App 的干擾。
本項目旨在開發一套**軟硬結合的 AIoT 系統**，不僅提供實體的沉浸式計時體驗，還引入**機器視覺（MediaPipe）**監測用戶精神狀態，並利用**大語言模型（LLM）**進行學習數據分析，實現從"被動計時"到"主動輔助"的跨越。

## 2. 項目目標

1.  **構建獨立運作的 IoT 終端：** 使用 ESP32 實現可離線運行的番茄鐘，支持標準番茄工作法計時與數據緩存。
2.  **實現閉環的專注力監測：** 通過 ESP32-CAM 與樹莓派後端聯動，利用 MediaPipe 實時檢測用戶疲勞/離席狀態，並自動控制計時器暫停/繼續。
3.  **搭建本地化數據中心：** 利用樹莓派 5 作為邊緣服務器，部署 Django 後端與輕量化 LLM，保障數據隱私並提供智能分析。
4.  **現代化前端展示：** 使用 React 開發響應式儀表板，展示學習曲線與 AI 建議。

---

## 3. 系統架構設計

本系統採用經典的 **邊緣計算 (Edge Computing)** 架構。樹莓派 5 作為核心邊緣網關與計算節點，承擔 AI 推理與業務邏輯；ESP32 系列芯片負責感知與執行。

### 3.1 系統拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph "感知與執行層 (IoT Edge)"
        ESP32[ESP32 番茄鐘主控]
        CAM[ESP32-CAM 攝像頭]
        Sensors[外設: 按鈕/蜂鳴器/屏幕]
        ESP32 --- Sensors
    end

    subgraph "核心計算層 (Raspberry Pi 5)"
        Daphne[Daphne ASGI Server]
        Django[Django Backend]
        DB[(PostgreSQL/SQLite)]
        Vision[MediaPipe Service]
        LLM["Local LLM (Ollama)"]

        Daphne --> Django
        Django <--> DB
        Django -- API 調用 --> LLM
        Vision -- 分析結果 --> Django
    end

    subgraph "應用層 Client"
        React[React Frontend App]
    end

    %% 通訊鏈路
    ESP32 -- "WebSocket (控制/狀態)" --> Daphne
    CAM -- "MJPEG Stream (影像流)" --> Vision
    React -- "REST API / WebSocket" --> Daphne

    %% 服務發現
    Django -. "UDP Broadcast (IP廣播)" .-> ESP32
    Django -. "UDP Broadcast (IP廣播)" .-> CAM

```

---

## 4. 技術選型詳細方案

### 4.1 硬件選型

- **核心服務器：** Raspberry Pi 5 (8GB RAM) - 能夠支撐 7B 參數以下的量化 LLM 及 MediaPipe 實時推理。
- **物聯網終端：** ESP32 (MicroPython) - 雙核性能足以處理異步網絡任務與本地邏輯。
- **視覺採集：** ESP32-CAM - 低成本影像採集方案。

### 4.2 軟件技術棧

| 模塊         | 技術組件                      | 選型理由                                               |
| :----------- | :---------------------------- | :----------------------------------------------------- |
| **後端框架** | **Python Django**             | 生態成熟，ORM 強大，便於快速開發。                     |
| **API 協議** | **DRF + Spectacular**         | 標準化 REST API 開發與文檔自動生成。                   |
| **實時通訊** | **Django Channels (Daphne)**  | 處理 WebSocket 連接，實現後端主動控制硬件。            |
| **身份驗證** | **Django-Rest-Knox**          | 比 SimpleJWT 更靈活的 Token 管理，支持服務端強制登出。 |
| **AI 視覺**  | **Google MediaPipe**          | 輕量級，在 CPU (RPi) 上的人臉關鍵點檢測性能優異。      |
| **AI 分析**  | **Ollama (Phi-3 / Gemma-2B)** | 適合邊緣設備運行的本地大模型管理工具。                 |
| **MCU 固件** | **MicroPython**               | 開發效率高，`uasyncio` 庫適合處理網絡並發。            |
| **前端框架** | **React.js**                  | 組件化開發，生態豐富，適合構建複雜儀表板。             |

---

## 5. 核心功能邏輯與流程

### 5.1 設備發現與連接機制

為了解決局域網 IP 變動問題，系統採用 UDP 廣播機制。

1. 樹莓派後端啟動後，週期性廣播自身 IP。
2. ESP32 監聽特定端口，獲取 IP 後發起 WebSocket 連接。

### 5.2 疲勞監測與自動暫停 (關鍵業務流程)

此流程展示了視覺 AI 如何介入物理計時器的運作。

```mermaid
sequenceDiagram
    participant U as 用戶
    participant CAM as ESP32-CAM
    participant AI as RPi MediaPipe
    participant BE as Django Backend
    participant ESP as ESP32 番茄鐘

    Note over U, ESP: 用戶開始學習，番茄鐘倒計時中

    loop 實時監控
        CAM->>AI: MJPEG 視頻流傳輸
        AI->>AI: 人臉關鍵點檢測 (Face Mesh)

        alt 檢測到閉眼/頭部低垂 > 3秒
            AI->>BE: 發送"疲勞"信號
            BE->>BE: 記錄異常事件
            BE->>ESP: WebSocket 指令: {action: "PAUSE"}
            ESP->>ESP: 暫停計時 & 蜂鳴器提示
            ESP->>U: 提醒用戶
        else 用戶回歸/睜眼
            AI->>BE: 發送"活躍"信號
            BE->>ESP: WebSocket 指令: {action: "RESUME"}
            ESP->>ESP: 恢復計時
        end
    end

```

### 5.3 數據同步策略 (Offline-First)

ESP32 具備本地緩存能力，確保網絡波動不丟失學習記錄。

```mermaid
stateDiagram-v2
    [*] --> Idle

    state "離線運行模式" as Offline {
        TimerRunning --> CacheData: 番茄鐘結束
        CacheData --> TimerRunning: 新週期開始
    }

    state "在線同步模式" as Online {
        ConnectServer --> UploadQueue: 檢測緩存隊列
        UploadQueue --> ClearCache: 服務器確認收到 (HTTP 201)
        ClearCache --> SyncTime: 同步服務器時間
    }

    Idle --> Offline: 網絡斷開
    Offline --> Online: 網絡恢復 (收到UDP廣播)
    Online --> Offline: 連接超時

```

---

## 6. 可行性分析

### 6.1 硬件性能可行性

- **樹莓派 5：** 4 核 Cortex-A76 處理器性能強勁。MediaPipe Face Mesh 在 CPU 模式下預計可達 15-20 FPS，滿足實時性要求。
- **ESP32-CAM：** 僅作為影像傳輸器，不進行複雜計算，帶寬佔用在局域網環境下可控（HVGA 解析度）。

### 6.2 技術實現可行性

- **Django Channels：** 使用 ASGI 異步服務器，能夠輕鬆處理 ESP32 的長連接心跳，延遲可控制在 100ms 級別。
- **MicroPython：** 利用 `uasyncio` 可實現非阻塞編程，確保在計時的同時能夠響應 WebSocket 暫停指令。

---

## 7. 項目開發計劃 (Roadmap)

```mermaid
gantt
    title AIoT 番茄鐘開發進度表
    dateFormat  YYYY-MM-DD

    section 基礎設施
    環境搭建(RPi/Django/Docker)   :a1, 2026-01-23, 5d
    設備發現(UDP廣播)開發         :a2, after a1, 5d

    section 物聯網端 (ESP32)
    MicroPython 番茄鐘邏輯        :b1, after a2, 7d
    WebSocket 客戶端實現          :b2, after b1, 6d
    %% 春節假期 (2/15-2/22) 暫停任務
    斷網緩存與同步機制            :b3, 2026-02-23, 7d

    section 後端核心 (Django)
    數據模型與 REST API           :c1, 2026-02-23, 11d
    Channels WebSocket 服務       :c2, after c1, 10d

    section AI 整合
    ESP32-CAM 串流調試            :d1, after c2, 5d
    MediaPipe 接入與邏輯判斷      :d2, after d1, 10d
    LLM 本地部署與 Prompt 調優    :d3, after d2, 7d

    section 前端與聯調
    React 儀表板開發              :e1, after d3, 12d
    全系統聯調與測試              :e2, after e1, 12d
```

## 8. 預期成果

1. 一套完整的源代碼。
2. 一台可演示的 AIoT 番茄鐘原型機。
