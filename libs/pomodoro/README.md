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
    - [預設模板與運行實例](#預設模板與運行實例)
    - [欄位定義](#欄位定義)
  - [雙層狀態機設計](#雙層狀態機設計)
    - [主狀態機 (PomodoroTimer / APomodoroTimer)](#主狀態機-pomodorotimer--apomodorotimer)
    - [次級狀態機 (\_SessionStateMachine / \_ASessionStateMachine)](#次級狀態機-_sessionstatemachine--_asessionstatemachine)
  - [技術實作細節](#技術實作細節)
    - [歷史紀錄 (add\_history)](#歷史紀錄-add_history)
  - [API 參考](#api-參考)
    - [同步模式 (PomodoroTimer)](#同步模式-pomodorotimer)
    - [非同步模式 (APomodoroTimer)](#非同步模式-apomodorotimer)
  - [狀態流轉圖](#狀態流轉圖)
  - [使用範例](#使用範例)
    - [同步版本 (推薦用於硬體驅動)](#同步版本-推薦用於硬體驅動)
    - [非同步版本 (推薦用於網頁或 GUI)](#非同步版本-推薦用於網頁或-gui)

---

## 模組結構

```
src/pomodoro/
├── __init__.py   # 對外公開接口，匯出同步與非同步 Timer
├── core.py       # [核心] 同步雙層狀態機實作 (適合嵌入式)
├── a_core.py     # [非同步] 非同步雙層狀態機實作 (基於 asyncio)
└── states.py     # [定義] 狀態與訊號常數、名稱映射
```

| 模組 | 說明 |
|------|------|
| `core.py` | 實作 `PomodoroTimer`。透過外部主動呼叫 `update()` 推進，無非同步負擔。 |
| `a_core.py` | 實作 `APomodoroTimer`。內部維護事件佇列與協程任務。 |
| `states.py` | 提供 `PomodoroState` 與 `PomodoroSignal` 類別，包含名稱查詢與常數定義。 |
| `__init__.py` | 封裝包路徑，支援 `from pomodoro import PomodoroTimer`。 |

## 核心概念概述

本系統採用 **雙層狀態機 (Dual-Layer State Machine)** 的設計模式：
- **層級化管理**：外層管理「大生命週期」(工作/暫停/待機)，內層管理「工作細節」(學習/短休息/長休息)。
- **上下文共享 (Context Driven)**：所有狀態變更與數據（如計數、剩餘時間）均存放於共享的 `context` 字典中。
- **雙模支援**：
    - **同步 (Sync)**：適合 ESP32 等資源受限環境，由開發者控制 `tick`。
    - **非同步 (Async)**：適合高階應用，自發運行且易於與其他非同步 I/O 整合。

## MicroPython 相容性設計

套件在設計時確保了跨平台一致性：
- **常數優化**：在 MicroPython 下會自動使用 `micropython.const` 優化記憶體。
- **排程機制**：非同步模式支援 `uasyncio` 與標準 `asyncio`。
- **輕量化**：同步模式不引入任何非同步開銷，僅依賴 `time` 模組。

## 狀態與訊號定義

### PomodoroState（狀態）

定義於 `states.py`。除了常數外，還提供以下工具：
- **`get_name(id)`**：將狀態 ID 轉為字串 (如 `2` -> `"WORK"`)。
- **`ALL_STATES`**：可用於檢索所有定義好的狀態。

| 常數 | 值 | 說明 |
|------|----|------|
| `IDLE` | 0 | 待機：番茄鐘尚未開始。 |
| `PAUSE` | 1 | 暫停：暫停計時，保留當前進度。 |
| `WORK` | 2 | 運行：正在進行工作排程。 |
| `LEARNING` | 21 | 學習：(子) 專注學習期間。 |
| `REST` | 22 | 休息：(子) 放鬆期間。 |
| `LONG_REST` | 221 | 長休息：間隔達標後的長時間放鬆。 |
| `SHORT_REST` | 222 | 短休息：一般的短暫放鬆。 |

### PomodoroSignal（訊號）

驅動狀態機轉換的誘因。
- **`get_name(id)`**：訊號名稱查詢。

| 常數 | 值 | 說明 |
|------|----|------|
| `STOP` | 0 | 強制停止，返回 IDLE。 |
| `INTERRUPT` | 1 | 收到干擾，進入 PAUSE。 |
| `START` | 2 | 開始任務或從 PAUSE 恢復。 |
| `NEXT` | 3 | 時間抵達目標，進入下一個子階段。 |

## 上下文 (Context)

狀態機之間共享的一份資料字典，是整個系統的「單一事實來源」。

### 預設模板與運行實例
- **`INIT_CONTEXT`**：定義於 `core.py`，作為初始模板。
- **`self.context`**：實際運行時的字典，建構時可由用戶傳入自定義字典以複寫預設值。

### 欄位定義

| 欄位 | 預設值 | 說明 |
|------|--------|------|
| `target_count` | 4 | 目標總輪數。 |
| `current_count` | 1 | 當前進行到第幾輪。 |
| `learning_t` | 25 | 學習時長 (分鐘)。 |
| `short_rest_t` | 5 | 短休息時長 (分鐘)。 |
| `long_rest_t` | 15 | 長休息時長 (分鐘)。 |
| `long_rest_interval` | 4 | 觸發長休息的頻率。 |
| `countdown` | 0 | **核心屬性**：當前階段剩餘秒數 (同步模式下由 `update` 動態寫入)。 |
| `trigger_time` | 0 | **重要**：預計切換到下一個階段的目標時間戳 (Unix Time)。 |
| `history` | `[]` | 存放歷史轉換紀錄的清單。 |

## 雙層狀態機設計

### 主狀態機 (PomodoroTimer / APomodoroTimer)
*掌握大局：*
1. **控制流程**：決定何時開始、暫停或完全停止。
2. **時間監控**：計算 `trigger_time`，並負責觸發整體的結束。
3. **事件中轉**：將外部輸入 (如按鈕訊號) 轉譯為狀態變更。

### 次級狀態機 (_SessionStateMachine / _ASessionStateMachine)
*處理細節：*
1. **內部循環**：專責「學習 <-> 休息」的切換。
2. **模式判定**：判斷當前是該進入「短休息」還是「長休息」。
3. **步進累加**：在切回學習狀態時自動遞增輪數 (`current_count`)。

## 技術實作細節

### 歷史紀錄 (add_history)
每當狀態發生變遷，系統會調用 `add_history` 紀錄：
- `time`: 變遷發生的 Unix 時間戳。
- `change`: 一個元組 `(old_state, new_state)`。
- `msg`: 描述變遷原因的文字訊息。

## API 參考

### 同步模式 (PomodoroTimer)
- **`start(data=None)`**: 手動啟動，從 IDLE 進入 WORK 並初始化 trigger_time。
- **`update(signal=None, timestamp=None)`**: 
    - 外部在 While 迴圈中應頻繁調用。
    - 若傳入 `signal`，則優先執行強制跳轉。
    - 若無訊號且時間超過 `trigger_time`，自動發送 NEXT 推向下一階段。
- **`now()`**: 取得當前 Context 的快照，並會動態計算精確的 `countdown` 殘量。

### 非同步模式 (APomodoroTimer)
- **`await start(data=None)`**: 啟動一個 Long-running 協程，內部會自行每秒倒數。
- **`await send_event(signal, msg=None)`**: 安全地將外部訊號壓入事件佇列。

## 狀態流轉圖

```mermaid
stateDiagram-v2
    state "IDLE (待機)" as idle
    state "WORK (工作中)" as work {
        [*] --> LEARNING
        LEARNING --> REST : 下一階段 (NEXT)
        REST --> LEARNING : 下一階段 (NEXT) / 輪數+1
    }
    state "PAUSE (暫停)" as pause
    
    [*] --> idle
    idle --> work : START / 設定 trigger_time
    work --> pause : INTERRUPT / 計算剩餘 countdown
    pause --> work : START / 補償 trigger_time
    work --> idle : STOP / 目標次數達成
    pause --> idle : STOP
```

## 使用範例

### 同步版本 (推薦用於硬體驅動)
```python
from pomodoro import PomodoroTimer, PomodoroSignal
import time

timer = PomodoroTimer()
timer.start() # 啟動第一輪

try:
    while timer.state != PomodoroState.IDLE:
        # 在遊戲或硬體迴圈中調用 update
        timer.update()
        
        info = timer.now()
        print(f"狀態: {info['sub_state']} | 剩餘: {info['countdown']:.1f}s", end="\r")
        time.sleep(0.1)
except KeyboardInterrupt:
    timer.update(signal=PomodoroSignal.STOP)
```

### 非同步版本 (推薦用於網頁或 GUI)
```python
import asyncio
from pomodoro import APomodoroTimer, PomodoroSignal

async def main():
    atimer = APomodoroTimer()
    
    # 在背景啟動
    loop_task = asyncio.create_task(atimer.start())
    
    await asyncio.sleep(5)
    print("發送暫停訊號...")
    await atimer.send_event(PomodoroSignal.INTERRUPT)
    
    await asyncio.sleep(2)
    await atimer.send_event(PomodoroSignal.START) # 繼續
    
    await loop_task # 等待全部結束

asyncio.run(main())
```