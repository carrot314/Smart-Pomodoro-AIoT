# 智慧番茄鐘系統 (Smart Pomodoro AIoT)

> 基於邊緣計算與 AI 視覺的主動式專注力輔助系統。

## 📖 項目簡介

本項目旨在開發一套**軟硬結合的 AIoT 系統**，不僅提供實體的沉浸式計時體驗，還引入**機器視覺（MediaPipe）**監測用戶精神狀態，並利用**大語言模型（LLM）**進行學習數據分析，實現從「被動計時」到「主動輔助」的跨越。

傳統番茄鐘缺乏數據記錄，純軟體番茄鐘則易受手機干擾。本系統通過 ESP32 終端與樹莓派邊緣服務器的聯動，提供一個獨立、智能且注重隱私的專注解決方案。

## ✨ 核心功能

- **獨立 IoT 終端**: 基於 ESP32 的實體番茄鐘，支持離線運行與本地數據緩存。
- **AI 疲勞監測**: 利用 ESP32-CAM 結合 MediaPipe 實時檢測閉眼或頭部低垂狀態，自動控制計時器暫停/繼續。
- **本地化數據中心**: 樹莓派 5 部署 Django 後端與輕量化 LLM (Ollama)，保障隱私並提供智能學習建議。
- **設備自動發現**: 應用 UDP 廣播機制，解決局域網 IP 變動問題，實現設備即插即用。
- **數據可視化**: React 構建的現代化儀表板，展示專注時長、效率曲線與 AI 分析報告。

## 🏗️ 系統架構

本系統採用經典的 **邊緣計算 (Edge Computing)** 架構：

- **核心邊緣層 (Raspberry Pi 5)**: 承擔 AI 推理 (MediaPipe/LLM)、業務邏輯 (Django) 與數據存儲。
- **感知執行層 (ESP32 / ESP32-CAM)**: 負責實體互動、影像採集與計時邏輯。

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

    ESP32 -- "WebSocket (控制/狀態)" --> Daphne
    CAM -- "MJPEG Stream (影像流)" --> Vision
    React -- "REST API / WebSocket" --> Daphne
```

## 🛠️ 技術棧

| 模塊         | 技術組件                  | 說明                                  |
| :----------- | :------------------------ | :------------------------------------ |
| **後端**     | Python Django + DRF       | 核心業務邏輯與 REST API               |
| **通訊**     | Django Channels (Daphne)  | WebSocket 實時控制與心跳維持          |
| **AI 視覺**  | Google MediaPipe          | 輕量級人臉關鍵點檢測 (CPU 友好)       |
| **AI 分析**  | Ollama (Phi-3 / Gemma-2B) | 本地運行的大語言模型服務              |
| **MCU 固件** | MicroPython               | ESP32 控制邏輯與網絡通訊 (`uasyncio`) |
| **前端**     | React.js                  | 數據儀表板與用戶界面                  |
| **數據庫**   | PostgreSQL / SQLite       | 數據持久化存儲                        |

## 📚 使用者案例 (Use Cases)

本系統主要包含以下核心交互場景：

- **UC01 啟動專注**: 用戶按下實體按鈕，系統開始計時並啟動 AI 監測。
- **UC02 疲勞自動暫停**: 檢測到閉眼 > 3 秒或離席時，自動暫停計時並蜂鳴提醒。
- **UC05 設備自動發現**: ESP32 上電後通過 UDP 監聽自動連接服務器。
- **UC06 離線數據同步**: 網絡斷開時數據存入 Flash，恢復後自動隊列上傳。

## 📅 開發計劃

1.  **基礎設施**: 環境搭建 (RPi/Django/Docker) & UDP 設備發現。
2.  **物聯網端**: MicroPython 邏輯、WebSocket 客戶端與斷點續傳。
3.  **後端核心**: 數據模型、REST API 與 Channels 服務。
4.  **AI 整合**: MediaPipe 串流對接與 LLM 本地部署。
5.  **前端聯調**: React 儀表板開發與全系統測試。

## 📂 文檔索引 (Documentation)

### 📊 管理文檔 (Management)
- [開發規範指南](docs/management/development_guidelines.md): 定義項目的代碼風格、命名規範與 Git 協作流程。
- [項目提案書](docs/management/project_proposal.md): 完整的項目背景、Use Cases 詳細定義與系統架構設計。
- [項目大綱](docs/management/project_outline.md): 項目核心結構與初期規劃。

### 📝 需求分析 (Requirements)
- [功能分析](docs/requirements/feature_analysis.md): 系統各模塊的功能點詳解。

### 🔬 技術研究 (Research)
- [Django Channels 研究](docs/research/django_channels.md): 基於 WebSocket 的實時通訊方案調研。
- [UDP 設備發現](docs/research/udp_discovery.md): 實現 IoT 設備自動發現與配對的技術細節。

## 👥 項目團隊

- **負責人**: 胡宇頡, 俞沛辰, 陳芷渝, 林郁荃
