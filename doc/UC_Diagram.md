# 智慧番茄鐘系統 - 使用者案例圖 (Use Case Diagram)

> 本圖表經過優化，採用「左至右」佈局減少線條交叉，並強化了模組邊界。

```mermaid
graph LR
    %% =======================
    %% Actors (行動者)
    %% =======================
    User((👤 使用者))
    System((🤖 系統 / AI))
    Device((📟 IoT 設備))

    %% =======================
    %% Use Cases (功能模組)
    %% =======================

    subgraph "1. 帳戶與計劃 (Web)"
        direction TB
        UC01([UC01 註冊與登入])
        UC02([UC02 自定義計劃])
    end

    subgraph "2. 專注執行 (IoT & AI)"
        direction TB
        subgraph "離線功能"
            UC03([UC03 本地啟動計時])
            UC04([UC04 手動控制])
        end
        subgraph "聯網增強"
            UC05([UC05 啟動智能專注])
            UC06([UC06 疲勞自動暫停])
        end
    end

    subgraph "3. 數據洞察 (Web)"
        direction TB
        UC07([UC07 查看儀表板])
        UC08([UC08 AI 學習建議])
    end

    subgraph "4. 底層維運 (System)"
        direction TB
        UC09([UC09 設備自動發現])
        UC10([UC10 離線數據同步])
    end

    %% =======================
    %% Relationships (關聯)
    %% =======================

    %% User Actions
    User --> UC01
    User --> UC02
    User --> UC03
    User --> UC04
    User --> UC05
    User --> UC07
    User --> UC08

    %% System/AI Actions
    System -.->|"監測介入"| UC06

    %% Device Actions
    Device --> UC09
    Device --> UC10

    %% Dependencies / Flows
    UC01 -.-> UC02
    UC05 -.-> UC06
    UC10 -.->|"數據上傳"| UC07

    %% =======================
    %% Styling (樣式)
    %% =======================
    classDef actor fill:#2d2d2d,stroke:#fff,stroke-width:2px,color:#fff;
    classDef web fill:#e1f5fe,stroke:#0277bd,stroke-width:1px,color:#000;
    classDef iot fill:#fff3e0,stroke:#ef6c00,stroke-width:1px,color:#000;
    classDef sys fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,color:#000;

    class User,System,Device actor;
    class UC01,UC02,UC07,UC08 web;
    class UC03,UC04,UC05,UC06 iot;
    class UC09,UC10 sys;
```
