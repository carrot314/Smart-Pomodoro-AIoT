# 項目開題報告：基於邊緣計算與 AI 視覺的智能番茄鐘系統

**項目名稱：** 智慧番茄鐘
**項目負責人：** 胡宇頡, 俞沛辰, 陳芷渝, 林郁荃
**日期：** 2026 年 1 月 18 日

<div style="page-break-after: always;"></div>

## 📖 目錄 (Table of Contents)

1. [項目背景與動機](#1-項目背景與動機)
2. [項目目標](#2-項目目標)
3. [系統功能與使用者案例 (System Functions & Use Cases)](#3-系統功能與使用者案例-system-functions--use-cases)
    - [3.1 使用者案例列表 (Use Case List)](#31-使用者案例列表-use-case-list)
    - [3.2 系統功能架構圖 (Use Case Diagram)](#32-系統功能架構圖-use-case-diagram)
        - [3.2.1 系統全景視圖 (System Context View)](#321-系統全景視圖-system-context-view)
        - [3.2.2 使用者互動視圖 (User Interaction View)](#322-使用者互動視圖-user-interaction-view)
        - [3.2.3 IoT 自動化視圖 (IoT Automation View)](#323-iot-自動化視圖-iot-automation-view)
    - [3.3 核心功能詳細規格 (Core Function Details)](#33-核心功能詳細規格-core-function-details)
4. [系統架構設計](#4-系統架構設計)
    - [4.1 系統拓撲圖 (System Topology)](#41-系統拓撲圖-system-topology)
5. [技術選型詳細方案](#5-技術選型詳細方案)
    - [5.1 硬件選型](#51-硬件選型)
    - [5.2 軟件技術棧](#52-軟件技術棧)
6. [核心功能邏輯與流程](#6-核心功能邏輯與流程)
    - [6.1 設備發現與連接機制](#61-設備發現與連接機制)
    - [6.2 疲勞監測與自動暫停 (關鍵業務流程)](#62-疲勞監測與自動暫停-關鍵業務流程)
    - [6.3 數據同步策略 (Offline-First)](#63-數據同步策略-offline-first)
7. [可行性分析](#7-可行性分析)
    - [7.1 硬件性能可行性](#71-硬件性能可行性)
    - [7.2 技術實現可行性](#72-技術實現可行性)
8. [項目開發計劃 (Roadmap)](#8-項目開發計劃-roadmap)
9. [預期成果](#9-預期成果)


<div style="page-break-after: always;"></div>

## 1. 項目背景與動機

在當前的學習與工作環境中，"番茄工作法"（Pomodoro Technique）是一種被廣泛驗證的時間管理方法。然而，傳統的物理番茄鐘缺乏數據記錄功能，而純軟件番茄鐘則容易受到手機其他 App 的干擾。
本項目旨在開發一套**軟硬結合的 AIoT 系統**，不僅提供實體的沉浸式計時體驗，還引入**機器視覺（MediaPipe）**監測用戶精神狀態，並利用**大語言模型（LLM）**進行學習數據分析，實現從"被動計時"到"主動輔助"的跨越。

## 2. 項目目標

1.  **構建獨立運作的 IoT 終端：** 使用 ESP32 實現可離線運行的番茄鐘，支持標準番茄工作法計時與數據緩存。
2.  **實現閉環的專注力監測：** 通過 ESP32-CAM 與樹莓派後端聯動，利用 MediaPipe 實時檢測用戶疲勞/離席狀態，並自動控制計時器暫停/繼續。
3.  **搭建本地化數據中心：** 利用樹莓派 5 作為邊緣服務器，部署 Django 後端與輕量化 LLM，保障數據隱私並提供智能分析。
4.  **現代化前端展示：** 使用 React 開發響應式儀表板，展示學習曲線與 AI 建議。

## 3. 系統功能與使用者案例 (System Functions & Use Cases)

本章節詳細描述系統的使用情境與核心功能規格。

### 3.1 使用者案例列表 (Use Case List)

**1. 用戶管理與個性化 (User Management)**

| ID       | 案例名稱             | 行動者 | 簡述                                                   | 使用模式 |
| :------- | :------------------- | :----- | :----------------------------------------------------- | :------- |
| **UC01** | **使用者註冊與登入** | 使用者 | 用戶建立帳戶並登入系統，以保存個人化的專注數據與設定。 | Online   |
| **UC02** | **自定義專注計劃**   | 使用者 | 用戶在前端設定每輪次數、專注時長、小休息與大休息時間。 | Online   |

**2. 專注執行與監測 (Focus Execution)**

本模組涵蓋兩類使用情境：基礎計時模式 (Offline) 與 智能增強模式 (AI Enhanced)。

| ID       | 案例名稱             | 行動者    | 簡述                                                          | 使用模式   |
| :------- | :------------------- | :-------- | :------------------------------------------------------------ | :--------- |
| **UC03** | **本地啟動與計時**   | 使用者    | 用戶利用實體按鈕啟動番茄鐘，硬件獨立進行倒計時與提醒。        | Standalone |
| **UC04** | **手動控制計時**     | 使用者    | 用戶通過按鈕手動暫停、繼續或重置當前計時。                    | Standalone |
| **UC05** | **啟動智能專注**     | 使用者    | 用戶啟動番茄鐘時，系統同步喚醒視覺監測並建立 WebSocket 連接。 | Connected  |
| **UC06** | **疲勞檢測自動暫停** | 系統 (AI) + IoT 設備 | 當視覺服務檢測到閉眼或離席時，後端主動發送指令暫停計時。      | Connected  |

**3. 數據回饋與分析 (Data & Insights)**

| ID       | 案例名稱             | 行動者 | 簡述                                                 | 使用模式 |
| :------- | :------------------- | :----- | :--------------------------------------------------- | :------- |
| **UC07** | **查看學習儀表板**   | 使用者 | 用戶在前端網頁查看專注時長統計、效率曲線與數據分析。 | Online   |
| **UC08** | **獲取 AI 學習建議** | 使用者 | 查看由本地 LLM 分析生成的學習狀態評估與改進建議。    | Online   |

**4. 系統維運 (System Operations)**

| ID       | 案例名稱         | 行動者       | 簡述                                                         | 使用模式      |
| :------- | :--------------- | :----------- | :----------------------------------------------------------- | :------------ |
| **UC09** | **設備自動發現** | IoT 設備 (ESP32) | 設備上電後通過 UDP 廣播自動發現服務器並建立連接。            | Local Network |
| **UC10** | **離線數據同步** | IoT 設備 (ESP32) | 網絡恢復後，自動將離線期間存儲在本地的專注記錄上傳至服務器。 | Connected     |

### 3.2 系統功能架構圖 (Use Case Diagram)

本章節透過三張不同視角的架構圖，分別從系統邊界、使用者互動以及 IoT 自動化邏輯來闡述功能運作。

#### 3.2.1 系統全景視圖 (System Context View)

此視圖展示了系統的整體邊界與模組劃分，區分了 Web 端功能群與 IoT 端功能群。

```mermaid
graph LR
    %% =======================
    %% 全局設定：讓線條變圓滑，避免雜亂折線
    %% =======================
    linkStyle default interpolation basis

    %% =======================
    %% Actors (行動者)
    %% =======================
    User((👤 使用者<br>Primary Actor))
    Device((📟 IoT 設備<br>Secondary Actor))

    %% =======================
    %% System Boundary (系統邊界)
    %% =======================
    subgraph System ["智慧番茄鐘服務平台 (Raspberry Pi Core)"]
        direction TB %% 強制系統內部由上而下排列

        %% --- Group 1: 純 Web 功能 (靠近上層) ---
        subgraph Group_Web ["🌐 Web 端功能 (帳戶 & 數據)"]
            direction TB
            UC01([UC01 註冊與登入])
            UC02([UC02 自定義計劃])
            UC07([UC07 查看儀表板])
            UC08([UC08 AI 學習建議])
            
            %% 排版微調：讓 UC01/02 在 UC07/08 上面
            UC01 ~~~ UC07
        end

        %% --- Group 2: IoT 核心功能 (靠近下層) ---
        subgraph Group_IoT ["⚙️ IoT 端功能 (專注 & 維運)"]
            direction TB
            
            subgraph Focus ["專注執行模組"]
                UC03([UC03 本地啟動計時])
                UC04([UC04 手動控制])
                UC05([UC05 啟動智能專注])
                UC06([UC06 疲勞自動暫停])
            end

            subgraph Infra ["底層連接模組"]
                UC09([UC09 設備自動發現])
                UC10([UC10 離線數據同步])
            end
        end
    end

    %% =======================
    %% 排版錨點 (Invisible Links)
    %% 用來固定模組的上下順序，防止亂跑
    %% =======================
    Group_Web ~~~ Group_IoT

    %% =======================
    %% Relationships (關聯)
    %% =======================

    %% --- User (左側連入) ---
    %% 連接到 Web 功能
    User --> UC01
    User --> UC02
    User --> UC07
    User --> UC08
    %% 連接到 IoT 功能
    User --> UC03
    User --> UC04
    User --> UC05

    %% --- Device (右側連入 - 只集中在下方) ---
    Device --> UC09
    Device --> UC10
    Device -.-> UC05

    %% --- Internal Logic (內部擴充) ---
    UC06 -.->|"&lt;&lt;extend&gt;&gt;<br>疲勞/離席"| UC05

    %% =======================
    %% Styling (樣式優化)
    %% =======================
    classDef actor fill:#333,stroke:#fff,stroke-width:2px,color:#fff;
    classDef web fill:#e3f2fd,stroke:#1565c0,stroke-width:1px,color:#0d47a1;
    classDef iot fill:#fff3e0,stroke:#e65100,stroke-width:1px,color:#bf360c;
    classDef sys fill:#f1f8e9,stroke:#33691e,stroke-width:1px,color:#1b5e20;
    classDef infra fill:#f3e5f5,stroke:#7b1fa2,stroke-width:1px,color:#4a148c;

    class User,Device actor;
    class UC01,UC02,UC07,UC08 web;
    class UC03,UC04,UC05,UC06 iot;
    class UC09,UC10 infra;
    
    %% 設定系統邊界樣式，讓背景乾淨一點
    style System fill:#fafafa,stroke:#666,stroke-width:2px,stroke-dasharray: 5 5
    style Group_Web fill:#fff,stroke:none
    style Group_IoT fill:#fff,stroke:none
```
<div style="page-break-after: always;"></div>

#### 3.2.2 使用者互動視圖 (User Interaction View)

此視圖聚焦於使用者 (User) 與系統各項功能的直接互動關係，略去底層 IoT 細節。

```mermaid
graph LR
    %% 全局設定
    linkStyle default interpolation basis

    User((👤 使用者))

    subgraph "前端與業務邏輯 (Web & Logic)"
        direction TB
        
        subgraph "帳戶與數據"
            UC01([UC01 註冊與登入])
            UC02([UC02 自定義計劃])
            UC07([UC07 查看儀表板])
            UC08([UC08 獲取 AI 建議])
        end

        subgraph "實體操作"
            UC03([UC03 本地啟動計時])
            UC04([UC04 手動控制])
            UC05([UC05 啟動智能專注])
        end
    end

    %% 連線
    User --> UC01
    User --> UC02
    User --> UC07
    User --> UC08
    User --> UC03
    User --> UC04
    User --> UC05

    %% 樣式
    classDef actor fill:#333,stroke:#fff,stroke-width:2px,color:#fff;
    classDef web fill:#e3f2fd,stroke:#1565c0,stroke-width:1px,color:#0d47a1;
    classDef iot fill:#fff3e0,stroke:#e65100,stroke-width:1px,color:#bf360c;

    class User actor;
    class UC01,UC02,UC07,UC08 web;
    class UC03,UC04,UC05 iot;

```

<div style="page-break-after: always;"></div>

#### 3.2.3 IoT 自動化視圖 (IoT Automation View)

此視圖展示了 IoT 設備如何與後端系統協作，以及 AI 監測的自動化流程。

```mermaid
graph LR
    %% 全局設定
    linkStyle default interpolation basis

    Device((📟 IoT 設備<br>ESP32/Cam))

    subgraph "邊緣計算服務 (Edge Server)"
        direction TB
        
        subgraph "連接與維運"
            UC09([UC09 設備自動接入])
            UC10([UC10 離線數據同步])
        end

        subgraph "AI 智能監測"
            UC05_Sys([UC05 智能專注數據流])
            UC06([UC06 疲勞自動暫停])
        end
    end

    %% 連線
    Device --> UC09
    Device --> UC10
    Device -.-> UC05_Sys

    %% 內部邏輯
    UC06 -.->|"&lt;&lt;extend&gt;&gt;<br>疲勞/離席"| UC05_Sys

    %% 樣式
    classDef device fill:#546e7a,stroke:#fff,stroke-width:2px,color:#fff;
    classDef infra fill:#f3e5f5,stroke:#7b1fa2,stroke-width:1px,color:#4a148c;
    classDef ai fill:#e0f2f1,stroke:#00695c,stroke-width:1px,color:#004d40;

    class Device device;
    class UC09,UC10 infra;
    class UC05_Sys,UC06 ai;
```

<div style="page-break-after: always;"></div>

### 3.3 核心功能詳細規格 (Core Function Details)

**UC01：使用者註冊與登入**

| UC01 使用者註冊與登入 |
| :----------------------------------------------------------- |
| **行為者** : 使用者<br><br>**目標** : 讓使用者能建立並驗證個人身分，安全地存取與保存其專注紀錄、個人化設定與AI分析結果。<br><br>**使用模式** : Online<br><br>**前置條件** :<br>1. 使用者可正常存取前端網頁介面。<br>2. 後端 Django 認證服務正常運作。<br>3. 系統處於 Online 模式。<br><br>**後置條件** :<br>1. 使用者成功登入系統。<br>2. 系統建立使用者會議。<br>3. 使用者可存取個人化功能。<br><br>**主要流程**<br>1. 使用者開啟系統前端登入頁面。<br>2. 使用者輸入帳號與密碼。<br>3. 系統將登入資訊送至後端進行驗證。<br>4. 後端驗證成功後回傳認證結果（Token / Session）。<br>5. 使用者成功進入系統首頁或個人儀表板。<br><br>**例外流程**<br>- **A1: 新使用者註冊**<br> 1. 使用者選擇「註冊帳戶」。<br> 2. 輸入必要資訊（帳號、密碼等）。<br> 3. 系統建立新使用者資料。<br> 4. 自動登入並導向首頁。<br><br>- **A2: 登入失敗**<br> 1. 若帳號或密碼錯誤，系統提示錯誤訊息並要求重新輸入。 |

<div style="page-break-after: always;"></div>

**UC04：手動控制計時**

| UC04 手動控制計時 |
| :----------------------------------------------------------- |
| **行為者** : 使用者<br><br>**目標** : 使用者透過 ESP32 實體按鈕，手動控制番茄鐘的暫停、繼續或重置，以因應臨時狀況或個人需求。<br><br>**使用模式** : Standalone（可支援 Connected）<br><br>**前置條件** :<br>1. ESP32 番茄鐘裝置已啟動。<br>2. 當前存在一個進行中的計時狀態。<br>3. 系統可在獨立式(Standalone)或連線式(Connected)模式下運作。<br><br>**後置條件** :<br>1. 計時器狀態依使用者操作更新（暫停／繼續／重置）。<br>2. Connected 模式，狀態同步回後端系統。<br><br>**主要流程**<br>1. 使用者在 **ESP32實體主控按鈕** 啟動番茄鐘計時。<br>2. ESP32 依按鍵事件判斷操作類型。<br>3. 系統執行對應動作：<br> - 暫停當前倒數<br> - 繼續計時<br> - 重置並回到初始狀態<br>4. 裝置更新顯示狀態與提示音效。<br><br>**替代流程**<br>- **A1: 重置計時**<br> 1. 使用者長按按鈕，系統立即終止本輪番茄鐘並清空暫存時間。<br><br>- **A2: Connected 模式同步**<br> 1. 全雙工(WebSocket連線存在)，ESP32 同步傳送狀態變更至後端。<br><br>**特殊需求**<br>1. 操作需具備低延遲（即時回應）。<br>2. 不依賴網路連線即可正常運作。 |

<div style="page-break-after: always;"></div>
**UC05 & UC06：智能專注與監測**

| UC5 啟動智能專注                                             |
| :----------------------------------------------------------- |
| **行為者** : 使用者、ESP32 主控、ESP32-CAM<br><br>**目標** : 啟動計時的同時，同步開啟視覺監測並確保數據流穩定傳輸。<br><br/>**前置條件** :<br>1. 使用者已在系統中配置過 ESP32 主控 與 ESP32-CAM。<br>2. 樹莓伺服器（Daphne/Django）運行中。<br>3. ESP32 與 CAM 已透過 UDP 廣播獲取 樹莓派後端 地址,並回傳自己 IP 位址至 Django 後端。<br><br>**結束狀態** : <br/>ESP32 開始倒計時，且 Django 後端收到來自 MediaPipe 的實時狀態反饋。<br><br>**主要流程**<br>1. 使用者在 **ESP32 主控** 啟動番茄鐘計時。<br>2. **ESP32 主控** 向 **Django 後端** 發送請求開始計時申請。<br>3. **Django 後端** 向 **ESP32-CAM** 發送喚醒指令（透過已建立的連線或 API）。<br>4. **ESP32-CAM** 開始推送 MJPEG 影像流至 **RPi 視覺服務 (MediaPipe)**。<br>5. **RPi 視覺服務 (MediaPipe)** 確認辨識到人臉關鍵點後，向後端發送「Ready」信號。<br>6. **Django 後端** 透過 WebSocket 指令通知 **ESP32 主控**。<br>7. **ESP32 主控** 啟動倒計時，並開啟 LED/螢幕提示進入監測狀態。<br><br>**例外流程**<br>- **E1: 影像流中斷或無法啟動**<br> 1. **Django 後端**檢測到無法連接到 **ESP32-CAM**，或無法獲取影像。<br> 2. **Django 後端**推送錯誤訊息至前端頁面或ESP32主控。<br> 3. **使用者選擇：**<br> (a) **降級執行：** 略過影像監測，轉為一般計時模式。<br> (b) **等待重連：** 等待ESP32-CAM重新連線。<br> (c) **中斷計時：** 中斷本次計時。<br><br>- **E2: MediaPipe 無法辨識使用者（環境過暗或無人）**<br> 1. **MediaPipe** 反饋 `NO_FACE_DETECTED` 給後端。<br> 2. **Django 後端**推送錯誤訊息至前端頁面或ESP32主控。<br> 3. **使用者選擇：**<br> (a) **降級執行：** 略過影像監測，轉為一般計時模式。<br> (b) **自行校正：** 調整攝像位置或環境等待MediaPipe辨識到使用者。<br> (c) **中斷計時：** 中斷本次計時。 |

<div style="page-break-after: always;"></div>

| UC06 疲勞檢測自動暫停                                        |
| :----------------------------------------------------------- |
| **行為者:** 系統 (AI) + IoT 設備<br>**目標:** 當檢測到疲勞或離席時，自動掛起計時並提醒用戶，待狀態恢復後自動繼續。<br><br>**前置條件:**<br>1. 已通過 UC05 啟動智能專注模式，WebSocket 連線正常。<br>2. 影像流正持續傳輸至 MediaPipe 服務。<br><br>**結束狀態:**<br>系統恢復計時，或因異常持續過久而終止本次專注。<br><br>**主要流程:**<br>1. **MediaPipe** 辨識到使用者閉眼、低頭或離席狀態。<br>2. **MediaPipe** 持續追蹤，確認該異常狀態超過 **5秒**。<br>3. **Django 後端** 接收到異常信號，記錄該異常事件至資料庫。<br>4. **Django 後端** 向 **ESP32 主控** 發送指令。<br>5. **ESP32 主控** 停止倒計時，通過蜂鳴器或其它外設提示使用者。<br>6. **MediaPipe** 檢測到使用者恢復專注狀態（睜眼且位於畫面中心）。<br>7. **Django 後端** 確認正常狀態持續超過 **5秒**（避免瞬時誤判）。<br>8. **Django 後端** 向 **ESP32 主控** 發送指令。<br>9. **ESP32 主控** 恢復倒計時。<br><br>**例外流程**<br>- **E1: 異常狀態持續過長（例如離席超過 10 分鐘）**<br><br>1. **Django 後端** 判定該次番茄鐘無效。<br>2. 發送指令關閉 **ESP32-CAM** 影像流以省電。<br>3. 自動結束本次專注 session 並標記為「未完成」。<br><br>- **E2: 暫停期間 WebSocket 斷線**<br>1. **ESP32 主控** 檢測到 Heartbeat 遺失。<br>2. 自動轉入「UC10 離線數據同步」模式，保存當前計時進度。 |

<div style="page-break-after: always;"></div>

**UC07 & UC08：數據展示與 AI 分析**

| UC07 查看學習儀表板                                          |
| :----------------------------------------------------------- |
| **行為者** : 使用者<br><br>**目標** : 透過視覺化圖表，直觀掌握歷史專注數據、疲勞頻率及效率趨勢。<br><br>**使用模式** : Online (連接 Django + React)<br><br>**前置條件** :<br>1. 使用者已完成註冊與登入 (UC01)。<br>2. 系統已累積歷史資料：包括基礎計時資料 (UC03) 及 AI 監測產生的疲勞事件記錄 (UC06)。<br>3. 後端服務 (Django/Daphne) 運行中。<br><br>**主要流程**<br>1. **使用者** 在 React 網頁端進入「專注報告」頁面發起請求。<br>2. **前端** 透過 REST API 向 Django 發送請求。<br>3. **Django 後端** 根據 `user_id` 從資料庫檢索 `FocusSession` 與 `FatigueEvent`。<br>4. **Django 後端** 處理數據（時長統計、效率映射、趨勢分析）並返回 JSON 格式數據。<br>5. **前端** 接收數據並渲染視覺化圖表（柱狀圖、效率曲線、熱圖）。<br>6. **使用者** 互動切換時間範圍（日/週/月）查看不同維度的分析。<br><br>**例外流程**<br>- **E1: 無數據狀態**<br> 1. 若為新用戶或無完成記錄。<br> 2. 系統顯示「尚未有記錄，快啟動你的第一個番茄鐘吧！」並引導至主頁面。<br><br>- **E2: 數據同步延遲**<br> 1. 若 ESP32 剛完成離線模式 (UC10) 的同步。<br> 2. 儀表板需點擊「重新整理」以獲取最新上傳的資料。 |

<div style="page-break-after: always;"></div>

| UC08 獲取 AI 學習建議                                        |
| :----------------------------------------------------------- |
| **行為者** : 使用者、系統 (Ollama LLM)<br><br>**目標** : 基於數據分析結果，由本地 AI 模型生成可落實的專注改進建議。<br><br>**使用模式** : Connected (需 RPi 運行的 Ollama 服務)<br><br>**前置條件** :<br>1. 符合 UC07 的資料基礎。<br>2. RPi 上的 Ollama 服務已啟動並掛載對應模型（如 Llama 3 或 Phi-3）。<br><br>**後置條件** :<br>使用者可根據 AI 建議，前往 UC02 調整其「自定義專注計劃」。<br><br>**主要流程**<br>1. **使用者** 在儀表板點擊「生成 AI 專注診斷」。<br>2. **Django 後端** 將最近 7 天的數據轉化為特徵文字。<br>3. **系統** 將特徵文字與預設指令 (Prompt) 合併。<br>4. **Django 後端** 透過 API 調用本地 Ollama 獲取分析文本。<br>5. **Django 後端** 接收 AI 返回的 Markdown 文字串並存入緩存。<br>6. **前端** 以「AI 導師的話」卡片展示診斷內容（專注力評級、具體建議、休息提醒）。<br><br>**例外流程**<br>- **E1: AI 服務逾時/未響應**<br> 1. **Django** 檢測到 Ollama 請求失敗。<br> 2. 系統切換至「基於規則的靜態建議」，確保用戶依然獲得基本的反饋。<br> 3. 提示用戶：「AI 深度分析服務忙碌中，當前顯示基礎建議」。<br><br>- **E2: 數據樣本過少**<br> 1. 若 Session 數量 < 3。<br> 2. AI 將返回「我還不夠了解你，請多進行幾次專注以便我給出精確建議」。 |

<div style="page-break-after: always;"></div>

| UC09 設備註冊與接入 (Device Registration & Access) |
| :--- |
| **行為者** : IoT 設備 (ESP32)<br><br>**目標** : 設備啟動時自動探索伺服器並建立連線；若無法連線則自動切換至離線運作模式。<br><br>**前置條件** :<br>1. IoT 設備已上電啟動。<br>2. **(僅連線模式)** IoT 設備與核心服務平台 (RPi) 位於同一區域網路 (LAN) 下且無客戶端隔離。<br><br>**結束狀態** : <br/>**情況 A (在家/連線):** 建立 WebSocket 連線，同步伺服器時間與狀態，進入「在線模式 (Online)」。<br>**情況 B (外出/離線):** 無法連接伺服器，使用本地 RTC 計時，進入「離線模式 (Offline)」。<br><br>**主要流程 (在家/連線模式)**<br>1. **IoT 設備** 啟動或重連時，向 LAN 發送 UDP 廣播封包（含握手請求）。<br>2. **Django 後端** 監聽到廣播，驗證格式後回傳 Server IP 與 Port。<br>3. **IoT 設備** 收到 IP 後，向 **Django 後端** 發起 WebSocket 連線請求。<br>4. **Django 後端** 驗證設備 Token 或 ID 有效性。<br>5. **Django 後端** 接受連線，並將當前計時狀態（剩餘時間/暫停中）推播給設備。<br>6. **IoT 設備** 更新本地顯示器，進入 **「在線模式 (Online)」**，啟用 AI 影像傳輸功能。<br><br>**例外流程 (外出/離線模式)**<br>- **E1: 服務器無回應 (外出或網路不通)**<br> 1. **IoT 設備** 在 5 秒內未收到 Server IP 回應（判斷為外出或 Server 未開啟）。<br> 2. **IoT 設備** 自動切換至 **「離線模式 (Offline)」**。<br> 3. **IoT 設備** 停用 AI 影像傳輸功能（節省電力與頻寬）。<br> 4. **IoT 設備** 啟用 Flash 本地存儲功能，準備記錄接下來的專注數據。<br> 5. **IoT 設備** 在背景啟動定時器，每隔 60 秒嘗試發送一次廣播（以便回家時自動重連）。<br><br>- **E2: 身份驗證失敗 (Auth Failed)**<br> 1. **Django 後端** 判定設備 ID 無效或被封鎖，拒絕連線 (HTTP 403)。<br> 2. **IoT 設備** 亮起錯誤指示燈 (Error LED) 並停止重試，等待人工排查。 |

<div style="page-break-after: always;"></div>

## 4. 系統架構設計

本系統採用經典的 **邊緣計算 (Edge Computing)** 架構。樹莓派 5 作為核心邊緣網關與計算節點，承擔 AI 推理與業務邏輯；ESP32 系列芯片負責感知與執行。

### 4.1 系統拓撲圖 (System Topology)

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

<div style="page-break-after: always;"></div>

## 5. 技術選型詳細方案

### 5.1 硬件選型

- **核心服務器：** Raspberry Pi 5 (8GB RAM) - 能夠支撐 7B 參數以下的量化 LLM 及 MediaPipe 實時推理。
- **物聯網終端：** ESP32 (MicroPython) - 雙核性能足以處理異步網絡任務與本地邏輯。
- **視覺採集：** ESP32-CAM - 低成本影像採集方案。

### 5.2 軟件技術棧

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

<div style="page-break-after: always;"></div>

## 6. 核心功能邏輯與流程

### 6.1 設備發現與連接機制

為了解決局域網 IP 變動問題，系統採用 UDP 廣播機制。

1. 樹莓派後端啟動後，週期性廣播自身 IP。
2. ESP32 監聽特定端口，獲取 IP 後發起 WebSocket 連接。

### 6.2 疲勞監測與自動暫停 (關鍵業務流程)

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

<div style="page-break-after: always;"></div>

### 6.3 數據同步策略 (Offline-First)

ESP32 具備本地緩存能力，確保網絡波動不丟失學習記錄。

```mermaid
stateDiagram-v2
    direction LR
    %% 設定方向為左右，視覺上更流暢

    state "💾 離線模式 (Offline)" as Offline {
        Running: 計時進行中
        Cache: 寫入 Flash 緩存
        
        Running --> Cache: 週期結束
        Cache --> Running: 開始新週期
    }

    state "☁️ 在線同步 (Online Sync)" as Online {
        Idle: 等待 / 心跳維持
        Upload: 隊列上傳 & 時間校正
        
        Idle --> Upload: 檢測到緩存
        Upload --> Idle: 同步完成
    }

    %% 狀態切換
    [*] --> Offline
    Offline --> Online: 網絡恢復 (UDP廣播)
    Online --> Offline: 連線中斷 / 超時
```

<div style="page-break-after: always;"></div>

## 7. 可行性分析

### 7.1 硬件性能可行性

- **樹莓派 5：** 4 核 Cortex-A76 處理器性能強勁。MediaPipe Face Mesh 在 CPU 模式下預計可達 15-20 FPS，滿足實時性要求。
- **ESP32-CAM：** 僅作為影像傳輸器，不進行複雜計算，帶寬佔用在局域網環境下可控（HVGA 解析度）。

### 7.2 技術實現可行性

- **Django Channels：** 使用 ASGI 異步服務器，能夠輕鬆處理 ESP32 的長連接心跳，延遲可控制在 100ms 級別。
- **MicroPython：** 利用 `uasyncio` 可實現非阻塞編程，確保在計時的同時能夠響應 WebSocket 暫停指令。

## 8. 項目開發計劃 (Roadmap)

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

## 9. 預期成果

1. 一套完整的源代碼。
2. 一台可演示的 AIoT 番茄鐘原型機。
