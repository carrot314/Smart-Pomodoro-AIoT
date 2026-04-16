# 待實現項目清單

> 本文件整理自 2026-04-16 的架構討論，涵蓋「操作代號標準化」與「歷史記錄資料架構」兩大主題。

---

## 一、操作代號標準化（已完成）

### ✅ `consumers.py` — ActionCode 重構
- [x] `ActionCode` 新增 `AI_RESUME = 204`
- [x] 重命名 `_ERROR_CODE_NAMES` → `_CODE_NAMES`，並補全所有代號說明
- [x] 新增 `build_msg(code)` 類方法，統一組裝 `[代號]說明` 格式字串
- [x] `_handle_signal()` 改用 `ActionCode.build_msg()` 寫入 `msg`（不再從前端取 `content.get("msg")`）
- [x] `cam_result()` AI 暫停段：使用 `SLEEP(202)` / `NOFACE(201)` 代號
- [x] `cam_result()` AI 恢復段：使用 `AI_RESUME(204)` 代號

### 操作代號對照表（供參考）

| 代號 | 名稱 | 說明 |
|------|------|------|
| 101  | USER_STOP    | 用戶主動停止 |
| 102  | USER_PAUSE   | 用戶主動暫停 |
| 103  | USER_RESUME  | 用戶主動恢復 |
| 201  | NOFACE       | AI偵測無人臉 |
| 202  | SLEEP        | AI偵測睡著 |
| 203  | YAWN         | AI偵測打哈欠 |
| 204  | AI_RESUME    | AI偵測使用者回來自動恢復 |

---

## 二、歷史記錄資料架構

### 設計原則
- **資料庫**：保存原始格式（整數狀態、Unix 時間戳、`[代號]說明` msg 字串）
- **API 輸出**：在 Serializer 層進行清洗，輸出「扁平化 + 語義化」格式
- **好處**：原始資料完整保留，可重算；展示層靈活不受儲存格式限制

### 原始儲存格式（DB）
```json
[
  {"time": 1775625777.88, "change": [0, 2], "msg": null},
  {"time": 1775625779.24, "change": [2, 1], "msg": "[102]用戶主動暫停"},
  {"time": 1775625780.10, "change": [1, 2], "msg": "[204]AI偵測使用者回來自動恢復"},
  {"time": 1775626577.88, "change": [2, 0], "msg": "[101]用戶主動停止"}
]
```

### API 輸出格式（清洗後）
```json
[
  {
    "time": "2025-05-06T10:29:37+08:00",
    "change": ["IDLE", "WORK"],
    "duration_s": 1.36,
    "action_code": null,
    "action_name": null
  },
  {
    "time": "2025-05-06T10:29:39+08:00",
    "change": ["WORK", "PAUSE"],
    "duration_s": 0.86,
    "action_code": 102,
    "action_name": "用戶主動暫停"
  },
  {
    "time": "2025-05-06T10:29:40+08:00",
    "change": ["PAUSE", "WORK"],
    "duration_s": 797.78,
    "action_code": 204,
    "action_name": "AI偵測使用者回來自動恢復"
  },
  {
    "time": "2025-05-06T10:42:58+08:00",
    "change": ["WORK", "IDLE"],
    "duration_s": null,
    "action_code": 101,
    "action_name": "用戶主動停止"
  }
]
```

---

## 三、待實現項目

### [ ] 1. `models.py` — 新增 `end_reason` 欄位

在 `Pomodoro` model 新增 `end_reason` 欄位，解決 `is_completed=False` 語義模糊問題。

```python
class EndReason(models.TextChoices):
    IN_PROGRESS  = "IN_PROGRESS",  "進行中"
    COMPLETED    = "COMPLETED",    "正常完成"
    USER_STOP    = "USER_STOP",    "用戶手動停止"
    DISCONNECTED = "DISCONNECTED", "連線中斷"

# 新增至 Pomodoro model
end_reason = models.CharField(
    max_length=20,
    choices=EndReason.choices,
    default=EndReason.IN_PROGRESS,
    help_text="結束原因",
)
```

**需執行 Migration。**

**`is_completed` 與 `end_reason` 的對應關係：**

| 觸發點 (`consumers.py`) | `is_completed` | `end_reason` |
|---|---|---|
| `_update_loop` 正常結束 | `True` | `COMPLETED` |
| `_handle_signal(stop)` | `False` | `USER_STOP` |
| `disconnect()` 強制中止 | `False` | `DISCONNECTED` |
| 每次心跳 `_save_pomodoro_record` | `False` | `IN_PROGRESS`（不動） |

---

### [ ] 2. `pomodoros/history_utils.py` — 新增獨立的歷史記錄清洗函數

新增 `history_utils.py` 作為獨立模組，存放歷史記錄的處理工具函數，供 Serializer 與未來的儀表板 API 共用。

```python
# backend/pomodoros/history_utils.py

"""番茄鐘歷史記錄清洗工具

提供原始 history 資料到語義化格式的轉換函式，
以及儀表板所需統計指標的計算函式。
"""

import re
from datetime import datetime, timezone, timedelta
from typing import Any

from pomodoro import PomodoroState

_TZ_TAIPEI = timezone(timedelta(hours=8))
_MSG_PATTERN = re.compile(r"^\[(\d+)\](.+)$")


def clean_history(raw_history: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """將原始 history 清洗為扁平化語義格式，供 API 輸出使用。

    處理內容：
    1. `change` 整數映射為狀態名稱字串（如 [0, 2] → ["IDLE", "WORK"]）
    2. `time` Unix 時間戳轉為 ISO 8601 字串（UTC+8）
    3. `duration_s` 計算本筆至下一筆的持續秒數（最後一筆為 null）
    4. `msg` 解析為 `action_code`（int）與 `action_name`（str）

    Args:
        raw_history (list[dict[str, Any]]): 從資料庫讀取的原始歷史記錄列表。

    Returns:
        list[dict[str, Any]]: 清洗後的歷史記錄列表。
    """
    result = []
    for i, entry in enumerate(raw_history):
        from_s, to_s = entry["change"]
        change = [PomodoroState.get_name(from_s), PomodoroState.get_name(to_s)]

        dt = datetime.fromtimestamp(entry["time"], tz=_TZ_TAIPEI)
        time_str = dt.isoformat()

        duration_s = (
            round(raw_history[i + 1]["time"] - entry["time"], 3)
            if i + 1 < len(raw_history)
            else None
        )

        action_code, action_name = None, None
        m = _MSG_PATTERN.match(entry.get("msg") or "")
        if m:
            action_code = int(m.group(1))
            action_name = m.group(2)

        result.append({
            "time": time_str,
            "change": change,
            "duration_s": duration_s,
            "action_code": action_code,
            "action_name": action_name,
        })
    return result


def compute_stats(raw_history: list[dict[str, Any]]) -> dict[str, Any]:
    """從原始 history 計算儀表板統計指標。

    Args:
        raw_history (list[dict[str, Any]]): 原始歷史記錄列表。

    Returns:
        dict[str, Any]: 包含以下統計欄位：
            - focus_seconds (float): 總專注秒數（WORK 狀態的累計時長）
            - ai_pause_count (int): AI 自動暫停次數（代號 201/202）
            - user_pause_count (int): 用戶手動暫停次數（代號 102）
    """
    focus_seconds = 0.0
    ai_pause_count = 0
    user_pause_count = 0

    for i, entry in enumerate(raw_history):
        from_s, to_s = entry["change"]
        msg = entry.get("msg") or ""

        # 專注時長：從 WORK(2) 轉出時，累計持續時間
        if from_s == 2 and i + 1 < len(raw_history):
            focus_seconds += raw_history[i + 1]["time"] - entry["time"]

        # 依代號分類暫停事件
        m = _MSG_PATTERN.match(msg)
        if m:
            code = int(m.group(1))
            if code in (201, 202):   # NOFACE / SLEEP
                ai_pause_count += 1
            elif code == 102:         # USER_PAUSE
                user_pause_count += 1

    return {
        "focus_seconds": round(focus_seconds, 3),
        "ai_pause_count": ai_pause_count,
        "user_pause_count": user_pause_count,
    }
```

---

### [ ] 3. `serializers.py` — `PomodoroSerializer` 覆寫 `to_representation`

在 `PomodoroSerializer` 覆寫 `to_representation`，呼叫 `clean_history()` 清洗歷史記錄，並附加 `stats` 統計物件。

```python
# 在 PomodoroSerializer 內新增：

from .history_utils import clean_history, compute_stats

def to_representation(self, instance: Pomodoro) -> dict[str, Any]:
    """覆寫輸出格式，對 history 進行語義化清洗並附加統計資訊。"""
    data = super().to_representation(instance)
    raw_history = instance.history or []
    data["history"] = clean_history(raw_history)
    data["stats"] = compute_stats(raw_history)
    return data
```

輸出結構新增 `stats` 區塊：
```json
{
  "id": 42,
  "history": [ ... ],
  "stats": {
    "focus_seconds": 1458.2,
    "ai_pause_count": 2,
    "user_pause_count": 1
  }
}
```

---

### [ ] 4. `consumers.py` — 寫入 `end_reason`（依賴項目 1）

在各結束點更新 `end_reason`，需先完成 `models.py` 的 Migration。

修改 `_save_pomodoro_record()` 的傳入資料，或在各觸發點分別寫入：

| 修改位置 | 寫入值 |
|---|---|
| `_handle_signal(action="stop")` | `end_reason="USER_STOP"` |
| `disconnect()` 強制中止 | `end_reason="DISCONNECTED"` |
| `_update_loop` 正常結束 | `end_reason="COMPLETED"` |

---

### [ ] 5. 儀表板 API（未來）

提供日/週/月聚合的統計 API，供熱力圖等視覺化組件使用。

```
GET /api/pomodoros/stats/?date_from=2025-05-01&date_to=2025-05-31
```

回傳結構（構想）：
```json
{
  "summary": {
    "total_focus_seconds": 86400,
    "completed_sessions": 12,
    "total_ai_pauses": 8,
    "total_user_pauses": 3
  },
  "daily": [
    {
      "date": "2025-05-06",
      "focus_seconds": 5400,
      "completed_sessions": 2,
      "ai_pause_count": 1
    }
  ]
}
```

---

## 四、實施優先順序

```
① [ ] history_utils.py 建立（無依賴，可立即做）
② [ ] PomodoroSerializer.to_representation 整合 clean_history
③ [ ] models.py 新增 end_reason + Migration
④ [ ] consumers.py 寫入 end_reason
⑤ [ ] 儀表板 API（最後，依賴前四項）
```
