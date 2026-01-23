# 主題簡介：結合專注度分析的智慧番茄鐘(Smart Pomodoro)

本專案旨在將傳統的「番茄工作法（Pomodoro Technique）」數位化與智慧化。透過物聯網（IoT）與電腦視覺（Computer Vision）技術，即時偵測使用者的精神狀態（如疲勞、分心、離席），並據此自動調整計時與休息提醒，提供客觀的專注度數據分析，協助使用者提升學習與工作效率。

---

# 動機與目的

## 一. 研究動機

在資訊爆炸的時代，人們在學習或工作時容易受到外部干擾（如手機通知）或內部因素（如精神疲勞）影響，導致效率低落。傳統的番茄鐘軟體僅能提供倒數計時功能，卻無法確認使用者**是否真正處於專注狀態**。此外，使用者往往難以察覺自身何時開始疲勞或分心，缺乏客觀數據來優化個人的時間管理策略。

## 二. 研究目的

本專案開發一套軟硬體整合的系統，達成以下具體目的：

- **非接觸式監測**：利用影像辨識技術，在不穿戴額外裝置的前提下，自動偵測使用者是否在座位上。
- **疲勞與分心預警**：透過偵測眨眼頻率、打哈欠、視線偏移等特徵，判斷使用者是否疲勞，並適時發出休息提醒，避免無效學習。
- **智慧化計時控制**：當偵測到使用者離席時，番茄鐘自動暫停；回到座位後自動繼續，確保計時的真實性。
- **數據化回饋**：記錄每次專注時段的狀態，生成專注度報表，協助使用者了解自己的高效時段。

---

# 開發工具與技術架構

本系統採用前後端分離架構，結合邊緣運算與雲端服務的概念進行開發。

## 一、軟體技術 (Software)

### 1. 後端框架：Django (Python)

- **角色**：核心伺服器與 API 管理。
- **選用理由**：Django 擁有強大的安全性與成熟的生態系。利用 `Django Channels` 實現 WebSocket 協定，能夠低延遲地接收 ESP32 傳來的影像串流，並即時將分析結果推播至前端。
- **核心功能**：RESTful API 介面、WebSocket 視訊流處理、使用者權限管理。

### 2. 前端框架：React.js

- **角色**：使用者介面 (UI) 與數據視覺化。
- **選用理由**：元件化設計便於維護，透過 Virtual DOM 實現高效的畫面更新，適合用來展示即時的視訊畫面、計時器跳動與專注度圖表。

### 3. 資料庫：MongoDB

- **角色**：數據存儲。
- **選用理由**：本系統需記錄大量的時間序列數據（如每分鐘的專注指數、疲勞事件日誌），NoSQL 資料庫在處理這類非結構化或半結構化數據時，比傳統關聯式資料庫更具彈性與效能。

### 4. AI 識別：MediaPipe

- **角色**：電腦視覺推論引擎。
- **選用理由**：Google 開發的輕量級機器學習框架，專為即時串流設計。
- **應用方式**：
  - **Face Landmarker**：偵測臉部 478 個關鍵點。
  - **特徵提取**：計算「眼睛閉合度 (EAR)」判斷眨眼與睡眠；計算「嘴巴張開度 (MAR)」判斷打哈欠；利用「頭部姿態 (Head Pose)」判斷是否低頭或轉頭分心。

## 二、硬體設備 (Hardware)

### 1. 運算主機：Raspberry Pi 5 (8GB)

- **角色**：邊緣運算伺服器 (Edge Server)。
- **規格優勢**：Pi 5 具備優異的 CPU 效能，足以同時運行 Django 網頁伺服器與 MediaPipe 的 AI 推論模型，實現本地端的即時影像分析，保障數據隱私並降低延遲。

### 2. 影像採集：ESP32-CAM

- **角色**：物聯網攝影終端 (IoT Camera)。
- **功能**：作為輕量化的影像擷取裝置，負責拍攝使用者畫面，並透過 Wi-Fi 以 WebSocket 或 TCP 協定將影像串流傳輸至樹莓派主機，成本低廉且易於架設。

---

# 系統流程圖

本系統的運作邏輯分為「影像處理流程」與「狀態決策流程」兩大部分。

## 一、系統架構圖

```mermaid
graph TD
    User((使用者)) -->|影像擷取| CAM[視訊設備]
    CAM -->|視訊流| Server[樹莓派 5 / Django Server]

    subgraph "Raspberry Pi 5 (核心運算)"
        Server -->|分派任務| AI[MediaPipe 推論模組]
        AI -->|特徵數據: 閉眼/哈欠/離席| Logic[狀態決策邏輯]
        Logic -->|存儲紀錄| DB[(MongoDB)]
        Logic -->|即時狀態推送| WS[WebSocket Consumer]
    end

    WS -->|更新 UI & 計時狀態| FE[React 前端介面]
    FE -->|查看報表| User
```

```mermaid
graph TD
    subgraph Backend["RaspberryPi5 Backend"]
        D["Django Daphne"]
        DB[(SQLite Postgres)]
        AI_Vision["MediaPipe Process"]
        AI_LLM["Ollama Local LLM"]

        D --> DB
        DB --> D
        D --|API Request|--> AI_LLM
        AI_Vision --|Analysis Result|--> D
    end

    subgraph Frontend["Frontend"]
        React["React Web App"]
    end

    subgraph IoT["IoT Devices"]
        ESP32["ESP32 Tomato Timer"]
        Cam["ESP32 CAM"]
    end

    ESP32 --|WebSocket Data Control|--> D
    React --|REST API WebSocket|--> D

    D -. |UDP Broadcast IP| .-> ESP32
    D -. |UDP Broadcast IP| .-> Cam

    Cam --|MJPEG Stream HTTP|--> AI_Vision

    AI_Vision --|User Sleeping|--> D
    D --|Pause Timer|--> ESP32
```

## 二、運作邏輯說明

1. 初始化連接：ESP32-CAM 啟動後，通過 WebSocket 連線至樹莓派上的 Django 伺服器並進行身份驗證。
2. 影像串流與分析：
   - ESP32 持續傳送影像幀 (Frames)。
   - Django 接收影像後，透過非同步執行緒呼叫 MediaPipe 進行臉部特徵點分析。
3. 狀態判斷：
   - 離席偵測：若畫面中無人臉，標記為「離席」，系統自動暫停番茄鐘。
   - 疲勞偵測：若偵測到連續長時間閉眼（睡眠）或高頻率打哈欠，標記為「疲勞」，系統發出警示音或彈跳視窗。
   - 專注狀態：若人臉正對螢幕且無上述異常，標記為「專注」，計時器持續運行。
4. 前端回饋：React 前端即時接收後端傳來的狀態碼（JSON），同步更新畫面上的計時器狀態、視訊預覽框上的特徵點繪製，以及即時的專注度數值。

CAM 初次啓動

```mermaid
sequenceDiagram
    autonumber
    box CAM
        participant CAM as ESP32-CAM
    end
    box Raspberry Pi 5
        participant Django as Django Server
        participant DB as MongoDB
    end

    CAM->>Django: 發送註冊請求
    activate Django

    Note right of Django: 執行內部註冊模塊邏輯

    Django->>DB: 儲存設備資訊 (ID/Type)
    activate DB
    DB-->>Django: 確認存入
    deactivate DB

    Note right of Django: 產生 Token

    Django-->>CAM: 回傳註冊結果 (Token)
    deactivate Django
````
