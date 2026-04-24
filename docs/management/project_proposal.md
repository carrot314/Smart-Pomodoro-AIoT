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
| **UC03** | **本地啟動與計時**   | 使用者    | 使用者利用設備實體按鍵直接啟動專注，由設備獨立計時與提醒。        | Standalone |
| **UC04** | **手動控制計時**     | 使用者    | 使用者透過設備按鍵手動執行暫停、繼續或重置等操作。                    | Standalone |
| **UC05** | **啟動智能專注**     | 使用者    | 啟動專注的同時，系統同步啟態視覺監測模組，確保追蹤狀態。 | Connected  |
| **UC06** | **疲勞檢測自動暫停** | 系統 (AI) | 當視覺分析偵測到持續的異常狀態，由系統自動發出警告並暫停計時。      | Connected  |

**3. 數據回饋與分析 (Data & Insights)**

| ID       | 案例名稱             | 行動者 | 簡述                                                 | 使用模式 |
| :------- | :------------------- | :----- | :--------------------------------------------------- | :------- |
| **UC07** | **查看學習儀表板**   | 使用者 | 透過視覺化圖表查看歷史專注時數、連勝紀錄與效率波動。 | Online   |
| **UC08** | **獲取 AI 學習建議** | 使用者 | 檢視由系統分析歷史數據後，產生之文字化個人學習建議與指導。    | Online   |

**4. 系統維運 (System Operations)**

| ID       | 案例名稱         | 行動者       | 簡述                                                         | 使用模式      |
| :------- | :--------------- | :----------- | :----------------------------------------------------------- | :------------ |
| **UC09** | **設備自動發現** | 智慧系統設備 | 設備開機後自動發出配對訊號，讓系統識別並建立安全連線。            | Local Network |
| **UC10** | **離線數據同步** | 智慧系統設備 | 當網域恢復連線後，設備自動上傳離線期間累積的專注記錄。 | Connected     |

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
| **行為者** : 使用者<br><br>**目標** : 讓使用者能建立並驗證個人身分，安全地存取與保存其專注紀錄、個人化設定與專屬數據分析。<br><br>**使用模式** : Online<br><br>**前置條件** :<br>1. 系統處於可連線狀態。<br>2. 使用者已連上系統的登入介面。<br><br>**後置條件** :<br>1. 使用者通過身分驗證，系統建立連線授權。<br>2. 使用者畫面導向至個人儀表板。<br><br>**主要流程**<br>1. 使用者在系統介面點擊「登入」。<br>2. 使用者輸入註冊的帳號及密碼。<br>3. 系統驗證帳號與密碼的正確性。<br>4. 系統驗證通過，產生並記錄授權憑證。<br>5. 系統將頁面導向至個人的學習儀表板。<br><br>**例外流程**<br>- **A1: 新使用者註冊**<br> 1. 在步驟 1，使用者選擇「註冊帳戶」。<br> 2. 使用者填寫必要資訊並提交。<br> 3. 系統驗證資訊格式，並確認帳號未重複。<br> 4. 系統建立新帳戶資料並自動登入。<br><br>- **A2: 登入失敗**<br> 1. 系統發現帳號不存在或密碼不符。<br> 2. 系統拒絕登入請求，顯示「帳號或密碼錯誤」提示並要求重試。 |

<div style="page-break-after: always;"></div>

**UC04：手動控制計時**

| UC04 手動控制計時 |
| :----------------------------------------------------------- |
| **行為者** : 使用者<br><br>**目標** : 使用者在計時過程中手動暫停、繼續或終止計時。<br><br>**使用模式** : Standalone（可支援 Connected）<br><br>**前置條件** :<br>1. 智慧番茄鐘設備正處於計時狀態中。<br><br>**後置條件** :<br>1. 計時器狀態同步更新。<br>2. (連線模式下) 系統與設備的狀態保持一致。<br><br>**主要流程**<br>1. 使用者按下設備的實體控制鍵。<br>2. 設備依據當前狀態判斷操作（如：正在計時則觸發「暫停」）。<br>3. 設備停止計時面板的倒數，並閃爍指示燈提示暫停中。<br>4. (連線狀態下) 系統同步顯示暫停狀態。<br><br>**替代流程**<br>- **A1: 強制重置計時**<br> 1. 使用者以長按等特定方式觸發終止控制。<br> 2. 設備立即終止當前回合，退回初始閒置狀態。<br><br>- **A2: 恢復計時**<br> 1. 在暫停狀態下，使用者再次按下控制鍵。<br> 2. 設備從中斷處接續倒數。<br><br>**特殊需求**<br>1. 操作需具備低延遲（即時回應）。<br>2. 不依賴網路連線即可正常運作。 |

<div style="page-break-after: always;"></div>
**UC05 & UC06：智能專注與監測**

| UC5 啟動智能專注                                             |
| :----------------------------------------------------------- |
| **行為者** : 使用者、智慧番茄鐘設備、AI 視覺分析模組、主系統<br><br>**目標** : 啟動計時的同時，系統自動喚醒視覺分析，確保實時的狀態捕捉。<br><br/>**前置條件** :<br>1. 使用者已完成裝置的綁定。<br>2. 系統與各設備均處於連線狀態。<br><br>**結束狀態** : <br/>設備開始倒數，且系統接收並追蹤 AI 分析結果。<br><br>**主要流程**<br>1. 使用者啟動番茄鐘計時。<br>2. 系統接收計時開始的訊號。<br>3. 系統喚醒 AI 視覺分析模組，接收使用者畫面的特徵數據。<br>4. 視覺分析確認追蹤正常，回報準備就緒。<br>5. 系統向番茄鐘設備發出進入監測回饋。<br>6. 番茄鐘設備顯示倒計時並亮起監測提示燈。<br><br>**例外流程**<br>- **E1: 視覺分析啟動失敗**<br> 1. 系統無法喚醒視覺分析或無法接收畫面。<br> 2. 自動轉為純計時模式，提示影像異常。<br><br>- **E2: 無法辨識使用者（過暗或無人）**<br> 1. 視覺分析回報無法捕捉使用者面部。<br> 2. 系統觸發異常，自動暫停計時並發出提示。 |

<div style="page-break-after: always;"></div>

| UC06 疲勞檢測自動暫停                                        |
| :----------------------------------------------------------- |
| **行為者:** AI 視覺分析模組、主系統、智慧番茄鐘設備<br>**目標:** 智能識別使用者的疲勞或離席狀態，自動中斷計時以確保效率。<br><br>**前置條件:**<br>1. 系統已處於智能專注模式，視覺特徵持續截取中。<br><br>**結束狀態:**<br>計時暫停等待使用者恢復狀態，或因異常作廢當次計時。<br><br>**主要流程:**<br>1. AI 視覺分析模組持續追蹤使用者行為（如閉眼、離席）。<br>2. 發現異常狀態且持續超過容忍時間。<br>3. AI 視覺分析模組向主系統上報異常事件。<br>4. 主系統向設備下達「暫停」指令並在網頁提示使用者疲勞。<br>5. 設備暫停倒數，透過蜂鳴器或指示燈發出警示。<br>6. 使用者聽聞警示甦醒或回到座位。<br>7. 系統確認狀態恢復，指令設備繼續倒數。<br><br>**例外流程**<br>- **E1: 異常狀態持續過長**<br>1. 使用者遲遲未恢復狀態。<br>2. 系統判定該次專注無效，強制結束回合並標記為未完成。<br><br>- **E2: 與設備斷線**<br>1. 系統失去設備連線。<br>2. 設備轉為單機運作，保留進度待後續補上傳。 |

<div style="page-break-after: always;"></div>

**UC07 & UC08：數據展示與 AI 分析**

| UC07 查看學習儀表板                                          |
| :----------------------------------------------------------- |
| **行為者** : 使用者<br><br>**目標** : 透過視覺化圖表，直觀掌握過往的專注成效、疲勞頻率及效率趨勢。<br><br>**使用模式** : Online<br><br>**前置條件** :<br>1. 使用者登入系統且存有歷史記錄。<br><br>**主要流程**<br>1. 使用者在頁面點選「專注報告」。<br>2. 系統提取歷史專注資料、疲勞事件與設定檔。<br>3. 系統彙整計算（時長、分佈、連勝紀錄等）。<br>4. 系統將結果轉為視覺化圖表呈現至畫面上。<br>5. 使用者切換條件過濾，系統隨之重新繪製對應圖表。<br><br>**例外流程**<br>- **E1: 無數據狀態**<br> 1. 系統發現使用者為全新使用者且無紀錄。<br> 2. 顯示空狀態提示，引導使用者去建立。 |

<div style="page-break-after: always;"></div>

| UC08 獲取 AI 學習建議                                        |
| :----------------------------------------------------------- |
| **行為者** : 使用者、AI 專家分析模組<br><br>**目標** : 深究數據，由 AI 生成可落實的專注改進建議語彙。<br><br>**使用模式** : Online<br><br>**前置條件** :<br>1. 使用者擁有足夠數量的專注紀錄（如 3 筆以上）。<br><br>**後置條件** :<br>產生具體的文字改進建議供使用者參考。<br><br>**主要流程**<br>1. 使用者於頁面點擊「生成 AI 診斷」。<br>2. 系統針對專注數據進行特徵萃取（疲勞時機等）。<br>3. 系統提交特徵予分析模組演算。<br>4. 分析模組歸納模式，產出文字評估與指導。<br>5. 系統將文案回饋至使用者畫面。<br><br>**例外流程**<br>- **E1: 數據樣本過少**<br> 1. 系統判定紀錄不足。<br> 2. 中止分析，顯示「紀錄不足，請多記錄幾次」。<br><br>- **E2: 分析逾時**<br> 1. 分析單元耗時過久無回應。<br> 2. 系統直接顯示基礎規則的數據建議。 |

<div style="page-break-after: always;"></div>

| UC09 設備自動接入 |
| :--- |
| **行為者** : 智慧番茄鐘設備、主系統、使用者<br><br>**目標** : 設備開機即可被系統自動發現，無需繁瑣設定；無法連線時維持基本可用。<br><br>**前置條件** :<br>1. 智慧番茄鐘設備接上電源啟動。<br><br>**結束狀態** : <br/>【連線模式】設備獲得連線憑證，保持與系統狀態同步。<br>【離線模式】設備進入單機運作狀態。<br><br>**主要流程 (連線模式)**<br>1. 智慧番茄鐘設備發送配對廣播訊號。<br>2. 主系統接收訊號，並將新發現的設備顯示於網頁。<br>3. 使用者確認並點選「核准連線」。<br>4. 系統產生專用的連線授權金鑰予設備。<br>5. 設備利用金鑰向系統建立即時雙向連線。<br>6. 設備進入「連線模式」。<br><br>**例外流程 (外出/離線模式)**<br>- **E1: 系統無回應 (網路不通)**<br> 1. 設備訊號逾時未獲系統回應。<br> 2. 設備自動切換「離線模式」，關閉非必要連線功能。<br> 3. 設備啟用內部儲存，以單機計時模式運行。<br><br>- **E2: 授權無效遭拒**<br> 1. 系統判定設備憑證失效，拒絕連線。<br> 2. 設備亮起警示燈並停止連線嘗試，等候重新配對。 |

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
