# 🍅 Smart Pomodoro 背景架構與設計說明

## 目錄
- [🍅 Smart Pomodoro 背景架構與設計說明](#-smart-pomodoro-背景架構與設計說明)
  - [目錄](#目錄)
  - [模組結構](#模組結構)
  - [核心概念概述](#核心概念概述)
  - [MicroPython 相容性設計](#micropython-相容性設計)
  - [狀態與訊號定義](#狀態與訊號定義)
    - [PomodoroState（狀態）](#pomodorostate狀態)
    - [PomodoroSignal（訊號）](#pomodorosignal訊號)
  - [上下文 (Context)](#上下文-context)
    - [欄位定義（`INIT_CONTEXT` 預設值）](#欄位定義init_context-預設值)
  - [狀態機架構](#狀態機架構)
    - [主狀態機 (PomodoroTimer)](#主狀態機-pomodorotimer)
    - [次級狀態機 (\_SessionStateMachine)](#次級狀態機-_sessionstatemachine)
  - [輔助函數](#輔助函數)
    - [`add_history(context, from_state, to_state, msg=None)`](#add_historycontext-from_state-to_state-msgnone)
  - [API 參考](#api-參考)
    - [`PomodoroTimer(init_state=None, context=None)`](#pomodorotimerinit_statenone-contextnone)
    - [`await timer.send_event(event, msg=None)`](#await-timersend_eventevent-msgnone)
    - [`await timer.start(data=None)`](#await-timerstartdatanone)
    - [`timer.now() -> dict`](#timernow---dict)
  - [狀態流轉圖](#狀態流轉圖)
  - [使用範例](#使用範例)

## 模組結構

```
src/pomodoro/
├── __init__.py   # 對外公開接口，匯出 PomodoroTimer, PomodoroState, PomodoroSignal
├── core.py       # [核心] 雙層狀態機邏輯實作、上下文定義、歷史紀錄管理
└── states.py     # [定義] 狀態常數 (PomodoroState)、訊號常數 (PomodoroSignal) 及名稱映射
```

| 模組 | 說明 |
|------|------|
| `__init__.py` | 匯出外部可用的 API：`PomodoroTimer`, `PomodoroState`, `PomodoroSignal` |
| `core.py` | 包含 `PomodoroTimer` (主狀態機)、`_SessionStateMachine` (次級狀態機) 的具體邏輯實作，以及上下文的流轉管理與 `add_history` 輔助函數 |
| `states.py` | 定義 `PomodoroState`、`PomodoroSignal` 兩個類別，透過 `const()` 提供狀態/訊號的整數常數及名稱映射 |

## 核心概念概述

本系統採用 **雙層狀態機 (Dual-Layer State Machine)** 的設計模式來管理番茄鐘的運行。
番茄鐘的運作並非單一平面的狀態轉換，而是包含「整體工作進程的控制」與「工作期間反覆的學習/休息循環」。

- **上下文 (Context):** 狀態機之間共享的一份資料字典 (`INIT_CONTEXT`)，紀錄包括目標次數、當前次數、時間設定、倒數計時器以及歷史紀錄等資訊。詳見[上下文 (Context)](#上下文-context) 章節。
- **事件驅動 (Event-Driven):** 狀態轉換主要由外部訊號 (`PomodoroSignal`) 觸發，透過非同步事件佇列進行傳遞與處理。

## MicroPython 相容性設計

本庫在設計時同時考慮了 **CPython** 與 **MicroPython** 兩種運行環境，以下為關鍵的相容性處理：

| 項目 | CPython | MicroPython |
|------|---------|-------------|
| `const()` | 使用 fallback 替代函數（直接回傳原值） | 使用 `micropython.const` 進行記憶體優化 |
| `asyncio` | 標準庫 `asyncio` | 使用 `uasyncio` |
| 事件佇列 | `asyncio.Queue` / `asyncio.QueueEmpty` | 自行實作的輕量 `_Queue` / `_QueueEmptyError` |

> **設計原則：** 透過 `try/except ImportError` 或 `try/except AttributeError` 進行環境偵測，無需修改代碼即可在兩個平台上運行。

## 狀態與訊號定義

### PomodoroState（狀態）

定義於 `states.py`，使用整數常數搭配 `const()` 以兼顧效能與可讀性。

| 常數 | 值 | 說明 |
|------|----|------|
| `IDLE` | 0 | 待機：番茄鐘尚未開始或已完全結束 |
| `PAUSE` | 1 | 暫停：中斷目前的進度，倒數暫停 |
| `WORK` | 2 | 工作/運行：正在進行番茄鐘排程（由次級狀態機接手） |
| `LEARNING` | 21 | 學習：（次級狀態）專注的工作期間 |
| `REST` | 22 | 休息：（次級狀態）工作後的放鬆期間 |

- **`get_name(state_id)`**：類別方法，將狀態 ID 轉換為名稱字串。
- **`ALL_STATES`**：所有狀態名稱的元組。

### PomodoroSignal（訊號）

| 常數 | 值 | 說明 |
|------|----|------|
| `STOP` | 0 | 停止當前活動 |
| `INTERRUPT` | 1 | 中斷當前活動 |
| `START` | 2 | 開始計時 |
| `NEXT` | 3 | 前進到下一個階段（內部使用） |

- **`get_name(signal_id)`**：類別方法，將訊號 ID 轉換為名稱字串。
- **`ALL_SIGNALS`**：所有訊號名稱的元組。

## 上下文 (Context)

上下文分為 **默認設置** 與 **運行實例** 兩個層級：

- **`INIT_CONTEXT`**（默認設置）：定義於 `core.py` 模組頂層，作為上下文的**預設模板**。當建構 `PomodoroTimer` 時未提供 `context` 參數，將自動複製此模板作為初始值。
- **`self.context`**（運行上下文）：狀態機實例在**實際運行過程中使用的上下文**。雙層狀態機之間共享同一份 `self.context`，所有倒數計時、次數累加、歷史紀錄等狀態變動都直接反映在此字典上。

### 欄位定義（`INIT_CONTEXT` 預設值）

| 欄位 | 預設值 | 說明 |
|------|--------|------|
| `start_time` | `None` | 番茄鐘開始運行的 Unix 時間戳 |
| `target_count` | `4` | 目標番茄鐘循環次數（達標後自動停止） |
| `current_count` | `1` | 目前正在進行的循環次數（從 1 開始） |
| `learning_t` | `25` | 每次專注學習的時長（單位：分鐘） |
| `short_rest_t` | `5` | 每次短休息的時長（單位：分鐘） |
| `long_rest_t` | `15` | 每次長休息的時長（單位：分鐘） |
| `long_rest_interval` | `4` | 每經歷幾次學習後進入長休息 |
| `countdown` | `0` | 當前狀態下的剩餘倒數計時（單位：秒） |
| `history` | `None` | 狀態轉換的歷史紀錄列表（初始化時自動設為 `[]`） |

> [!NOTE]
> 建立 `PomodoroTimer` 時可透過 `context` 參數傳入自訂字典，該字典將直接作為 `self.context` 使用，不會與 `INIT_CONTEXT` 合併。若未提供，則自動複製 `INIT_CONTEXT` 並初始化 `start_time` 與 `history`。

## 狀態機架構

### 主狀態機 (PomodoroTimer)

負責處理番茄鐘最上層的大生命週期邏輯。

- **管轄狀態:** `IDLE` (待機)、`WORK` (工作/運行)、`PAUSE` (暫停)
- **狀態轉換規則:**

| 來源狀態 | 訊號 | 目標狀態 | 回呼函數 |
|----------|------|----------|----------|
| `IDLE` | `START` | `WORK` | `_on_start` |
| `WORK` | `STOP` | `IDLE` | `_to_idle` |
| `WORK` | `INTERRUPT` | `PAUSE` | `_to_pause` |
| `PAUSE` | `START` | `WORK` | `_on_start` |
| `PAUSE` | `STOP` | `IDLE` | `_to_idle` |

- **負責職責:**
  1. 接收外部的 `START`, `STOP`, `INTERRUPT` 訊號。
  2. 維護整體的非同步輪詢迴圈 (`start` 方法)。
  3. 控制倒數計時 (`countdown`) 每秒遞減。
  4. 當計時歸零時，委派次級狀態機處理 `NEXT` 訊號切換學習/休息。
  5. 當工作次數達成目標時，自動觸發停止訊號進入待機。

### 次級狀態機 (\_SessionStateMachine)

負責處理番茄鐘進入 `WORK` 狀態後，內部的子狀態流轉。

- **管轄狀態:** `LEARNING` (學習)、`REST` (休息)
- **狀態轉換規則:**

| 來源狀態 | 訊號 | 目標狀態 | 回呼函數 |
|----------|------|----------|----------|
| `LEARNING` | `NEXT` | `REST` | `_to_rest` |
| `REST` | `NEXT` | `LEARNING` | `_to_learning` |

- **負責職責:**
  1. 處理內部的 `NEXT` 訊號，自動在「學習」和「休息」狀態間切換。
  2. 計算當前的休息應該是「短休息」還是「長休息」（`current_count % long_rest_interval == 0`）。
  3. 根據不同的時間設定，重置主狀態機的倒數計時 (`countdown`)。
  4. 當從休息切回學習時，自動累加 `current_count`。

## 輔助函數

### `add_history(context, from_state, to_state, msg=None)`

模組層級的輔助函數，負責將每次狀態轉換資訊寫入上下文的 `history` 列表。

每筆歷史紀錄包含：
| 欄位 | 型別 | 說明 |
|------|------|------|
| `time` | `float` | 轉換發生的 Unix 時間戳 |
| `change` | `tuple[int, int]` | `(來源狀態, 目標狀態)` |
| `msg` | `str \| None` | 附加說明文字 |

## API 參考

### `PomodoroTimer(init_state=None, context=None)`

建構主狀態機實例。

| 參數 | 型別 | 說明 |
|------|------|------|
| `init_state` | `int \| None` | 初始狀態，預設為 `PomodoroState.IDLE` |
| `context` | `dict \| None` | 初始上下文，若未提供則使用 `INIT_CONTEXT` 副本 |

### `await timer.send_event(event, msg=None)`

非同步地將事件訊號推送至主狀態機的事件佇列。

| 參數 | 型別 | 說明 |
|------|------|------|
| `event` | `int` | `PomodoroSignal` 列舉值 |
| `msg` | `str \| None` | 附加訊息，寫入歷史紀錄 |

### `await timer.start(data=None)`

啟動主狀態機的非同步輪詢迴圈。執行流程：
1. 觸發 `START` 訊號從 `IDLE` → `WORK`（或從 `PAUSE` → `WORK`）。
2. 建立並綁定次級狀態機。
3. 進入 `while` 迴圈持續監聽事件佇列並逐秒倒數。
4. 倒數歸零時委派次級狀態機處理 `NEXT`。
5. 達成 `target_count` 時自動停止。

### `timer.now() -> dict`

回傳當前狀態的完整快照，包含所有上下文欄位以及：
| 額外欄位 | 說明 |
|----------|------|
| `state` | 主狀態名稱字串（如 `"WORK"`, `"IDLE"`, `"PAUSE"`） |
| `sub_state` | 次級狀態名稱字串（如 `"LEARNING"`, `"REST"`），不在 WORK 時為 `None` |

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

## 使用範例

詳細的使用範例請參考 [`example.py`](./example.py)，以下為基本的使用流程：

```python
import asyncio
from pomodoro import PomodoroSignal, PomodoroState, PomodoroTimer

async def main():
    # 1. 建立番茄鐘（可自訂上下文覆蓋預設值）
    timer = PomodoroTimer(
        context={
            "start_time": None,
            "target_count": 4,
            "current_count": 1,
            "learning_t": 25,       # 學習 25 分鐘
            "short_rest_t": 5,      # 短休息 5 分鐘
            "long_rest_t": 15,      # 長休息 15 分鐘
            "long_rest_interval": 4, # 每 4 輪一次長休息
            "countdown": 0,
            "history": [],
        }
    )

    # 2. 啟動（非同步背景任務）
    timer_task = asyncio.create_task(timer.start())

    # 3. 查詢當前狀態
    snap = timer.now()
    print(snap["state"], snap["sub_state"], snap["countdown"])

    # 4. 中斷暫停
    await timer.send_event(PomodoroSignal.INTERRUPT, "使用者暫停")
    await timer_task  # 等待 start() 結束

    # 5. 恢復運行
    timer_task = asyncio.create_task(timer.start())
    await timer_task  # 等待自然結束

asyncio.run(main())
```