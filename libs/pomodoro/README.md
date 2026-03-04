# 🍅 Smart Pomodoro 背景架構與設計說明

## 目錄
- [模組結構](#模組結構)
- [核心概念概述](#核心概念概述)
- [狀態機架構](#狀態機架構)
  - [主狀態機 (PomodoroTimer)](#主狀態機-pomodorotimer)
  - [次級狀態機 (\_SessionStateMachine)](#次級狀態機-_sessionstatemachine)
- [狀態流轉圖](#狀態流轉圖)

## 模組結構

- `__init__.py`: 用來匯出外部可用的 API (例如 PomodoroTimer, PomodoroState)。
- `core.py`: **[核心]** 包含 `PomodoroTimer` 和 `_SessionStateMachine` 狀態機的具體邏輯實作，以及上下文的流轉管理。
- `states.py`: **[定義]** 存放列舉類別 (`Enum`) 如 `PomodoroState`, `PomodoroSignal` 以及主要的信號變量。

## 核心概念概述

本系統採用 **雙層狀態機 (Dual-Layer State Machine)** 的設計模式來管理番茄鐘的運行。
番茄鐘的運作並非單一平面的狀態轉換，而是包含「整體工作進程的控制」與「工作期間反覆的學習/休息循環」。

- **上下文 (Context):** 狀態機之間共享的一份資料字典 (`INIT_CONTEXT`)，紀錄包括目標次數 (`target_count`)、當前經歷次數 (`current_count`)、學習與休息的時間設定、倒數計時器 (`countdown`) 以及歷史紀錄 (`history`)。
- **事件驅動 (Event-Driven):** 狀態轉換主要由外部訊號 (`PomodoroSignal`) 觸發，透過非同步事件佇列 (`asyncio.Queue`) 進行傳遞與處理。

## 狀態機架構

### 主狀態機 (PomodoroTimer)

負責處理番茄鐘最上層的大生命週期邏輯。

- **管轄狀態:**
  - `IDLE` (待機): 番茄鐘尚未開始或已經完全結束。
  - `WORK` (工作/運行): 正在進行番茄鐘的排程 (交由次級狀態機接手具體倒數)。
  - `PAUSE` (暫停): 中斷目前的進度，倒數暫停。
- **負責職責:**
  1. 接收外部的 `START`, `STOP`, `INTERRUPT` 訊號。
  2. 維護整體的非同步輪詢迴圈 (`start` 方法)。
  3. 控制倒數計時 (`countdown`) 每秒遞減。
  4. 當工作次數達成目標時，自動觸發停止訊號進入待機。

### 次級狀態機 (\_SessionStateMachine)

負責處理番茄鐘進入 `WORK` 狀態後，內部的子狀態流轉。

- **管轄狀態:**
  - `LEARNING` (學習): 專注的工作期間。
  - `REST` (休息): 工作後的放鬆期間 (包含小休息與大休息)。
- **負責職責:**
  1. 處理內部的 `NEXT` 訊號，自動在「學習」和「休息」狀態間切換。
  2. 計算當前的休息應該是「短休息」還是「長休息」(`current_count % long_rest_interval == 0`)。
  3. 根據不同的時間設定，重置主狀態機的倒數計時 (`countdown`)。

## 狀態流轉圖

下列流轉圖展示了雙層狀態機的運作邏輯：

```mermaid
---
title: 番茄鐘雙層狀態機流轉圖
---
stateDiagram-v2
    state "待機 (IDLE)" as idle
    state "運行 (WORK)" as run
    state run {
        state "學習 (LEARNING)" as learning
        state "休息 (REST)" as rest

        [*] --> learning : 進入工作狀態
        learning --> rest : 學習計時結束 / 觸發 NEXT 
        rest --> learning : 休息計時結束 / 觸發 NEXT
        rest --> [*] : 達成 target_count 結束
    }
    state "暫停 (PAUSE)" as paused
    
    %% 初始狀態
    [*] --> idle

    %% 待機轉換
    idle --> run : 收到 START 訊號
    idle --> [*] : 系統關閉

    %% 運行轉換
    run --> paused : 收到 INTERRUPT 訊號
    run --> idle : 收到 STOP 訊號 / 目標達成

    %% 暫停轉換
    paused --> run : 收到 START 訊號 (繼續)
    paused --> idle : 收到 STOP 訊號 (終止)
```