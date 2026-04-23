"""番茄鐘歷史記錄清洗工具

提供原始 history 資料到語義化時間段格式的轉換函式，
以及儀表板所需統計指標的計算函式。
供 Serializer 層與未來的儀表板 API 共用。

**時間段模型（輸出格式）：**
每筆原始 history 記錄了「狀態切換事件」，
清洗後每筆代表一個「時間段」：
    - start_time: 進入此狀態的時間（ISO 8601，UTC+8）
    - end_time:   離開此狀態的時間（ISO 8601，UTC+8），最後一筆為 null
    - state:      此段期間的狀態名稱（如 "WORK"、"PAUSE"）
    - duration:      持續分鐘（最後一筆為 null）
    - action_code:  觸發本次切換的操作代號（唯讀，來自 msg）
    - action_name:  代號說明（唯讀，從代號查表自動生成）
    - note:          用戶備注（可讀寫，來自 msg 代號後的文字）
"""

import re
from datetime import datetime, timedelta, timezone
from typing import Any

from pomodoro import PomodoroState

from .action_codes import ActionCode

# 台北時區 UTC+8
_TZ_TAIPEI = timezone(timedelta(hours=8))

# 解析 msg 格式「[代號]備注」，代號後的文字為用戶備注（可為空）
_MSG_PATTERN = re.compile(r"^\[(\d+)\](.*)$")

# 狀態名稱 → 整數值（_STATE_NAMES 的反向表）
_STATE_VALUES: dict[str, int] = {v: k for k, v in PomodoroState._STATE_NAMES.items()}


def _parse_msg(raw_msg: str) -> tuple[int | None, str | None, str | None]:
    """解析 msg 字串，拆出代號、說明、備注三部分。

    msg 格式為 ``[代號]備注文字``：
    - 代號（action_code）：方括號內的數字
    - 說明（action_name）：從 :attr:`ActionCode._CODE_NAMES` 查表自動生成，**不來自 msg**
    - 備注（note）：代號後的文字，為使用者可讀寫的附加說明

    Args:
        raw_msg (str): 原始 msg 字串。

    Returns:
        tuple: (action_code, action_name, note)，若無代號則全為 None。
    """
    m = _MSG_PATTERN.match(raw_msg)
    if not m:
        return None, None, None
    code = int(m.group(1))
    name = ActionCode.get_name(code)           # 說明從 ActionCode 查表
    note_text = m.group(2).strip() or None     # 代號後的文字 = 用戶備注
    return code, name, note_text


def clean_history(raw_history: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """將原始 history 清洗為語義化時間段格式，供 API 輸出使用。

    每筆原始記錄代表「transition（狀態切換事件）」，
    清洗後改為「在 start_time 到 end_time 期間，處於 state 狀態」的時間段表示。

    處理內容：
    1. ``state``：由 ``change[1]``（to_s）映射為狀態名稱（如 "WORK"）
    2. ``start_time``：本筆的 Unix 時間戳轉為 ISO 8601（UTC+8）
    3. ``end_time``：下一筆的 Unix 時間戳轉為 ISO 8601（最後一筆為 null）
    4. ``duration``：end_time - start_time 的分鐘數（最後一筆為 null）
    5. ``action_code``：從 ``msg`` 的 ``[代號]`` 中提取（唯讀）
    6. ``action_name``：從代號查表自動生成（唯讀，不從 msg 讀取文字）
    7. ``note``：``msg`` 代號後的備注文字（前端可修改）

    Args:
        raw_history (list[dict[str, Any]]): 從資料庫讀取的原始歷史記錄列表。

    Returns:
        list[dict[str, Any]]: 清洗後的時間段列表，每筆包含：
            - start_time (str): 進入此狀態的 ISO 8601 時間
            - end_time (str | None): 離開此狀態的 ISO 8601 時間，最後一筆為 null
            - state (str): 此段的狀態名稱
            - duration (float | None): 持續分鐘，最後一筆為 null
            - action_code (int | None): 觸發切換的操作代號（唯讀）
            - action_name (str | None): 代號說明文字（唯讀，查表生成）
            - note (str | None): 用戶備注（可讀寫）
    """
    result = []
    for i, entry in enumerate(raw_history):
        _from_s, to_s = entry["change"]

        # 本時間段的狀態（進入的狀態 = to_s）
        state = PomodoroState.get_name(to_s)

        # start_time：本筆的 Unix 時間戳 → ISO 8601 (UTC+8)
        start_dt = datetime.fromtimestamp(entry["time"], tz=_TZ_TAIPEI)
        start_time = start_dt.isoformat()

        # end_time / duration_s：來自下一筆（最後一筆為 null）
        if i + 1 < len(raw_history):
            next_time = raw_history[i + 1]["time"]
            end_dt = datetime.fromtimestamp(next_time, tz=_TZ_TAIPEI)
            end_time: str | None = end_dt.isoformat()
            duration: float | None = round((next_time - entry["time"]) / 60, 2)
        else:
            end_time = None
            duration = None

        # 解析 msg：代號查表取 action_name，代號後文字為 note
        # note 只存在 msg 的 [code]note 格式裡，無 action_code 則 note=None
        raw_msg: str = entry.get("msg") or ""
        action_code, action_name, note = _parse_msg(raw_msg)

        result.append(
            {
                "start_time": start_time,
                "end_time": end_time,
                "state": state,
                "duration": duration,
                "action_code": action_code,
                "action_name": action_name,
                "note": note,
            }
        )
    return result


def reverse_clean_history(cleaned_history: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """將語義化時間段格式還原為資料庫原始格式，供 Serializer 寫入時使用。

    為 ``clean_history`` 的逆操作，支援時間段格式（含 start_time/state）
    與舊格式（含 time/change）的自動識別。

    **重要**：重組 msg 時，只儲存 ``[action_code][note]``，
    **不寫入 action_name**（說明文字由查表生成，不存資料庫）。

    Args:
        cleaned_history (list[dict[str, Any]]): 語義化時間段記錄（來自 API 輸出）。

    Returns:
        list[dict[str, Any]]: 還原為資料庫格式的記錄，每筆包含：
            - time (float): Unix 時間戳
            - change (list[int]): 整數狀態 [from_s, to_s]
            - msg (str | None): ``[代號]備注`` 格式，不含 action_name
    """
    result = []
    # 追蹤上一段的 to_s，用於推導下一段的 from_s
    prev_to_s: int = PomodoroState.IDLE

    for entry in cleaned_history:
        # ── 時間 ───────────────────────────────────────────────
        # 優先使用 start_time（新格式），向下相容 time（舊格式）
        raw_time = entry.get("start_time") or entry.get("time")
        if isinstance(raw_time, str):
            dt = datetime.fromisoformat(raw_time)
            time_unix = dt.timestamp()
        elif raw_time is not None:
            time_unix = float(raw_time)
        else:
            raise ValueError(f"history 沒有可用的時間欄位 (start_time 或 time): {entry}")

        # ── 狀態 ───────────────────────────────────────────────
        if "state" in entry:
            # 新格式：state 欄位
            state_val = entry["state"]
            to_s: int = (
                int(_STATE_VALUES.get(state_val, state_val))
                if isinstance(state_val, str)
                else int(state_val)
            )
            from_s: int = prev_to_s
        else:
            # 舊格式：change 欄位（向下相容）
            raw_change = entry.get("change", [prev_to_s, prev_to_s])
            from_raw, to_raw = raw_change
            from_s = (
                int(_STATE_VALUES.get(from_raw, from_raw))
                if isinstance(from_raw, str)
                else int(from_raw)
            )
            to_s = (
                int(_STATE_VALUES.get(to_raw, to_raw))
                if isinstance(to_raw, str)
                else int(to_raw)
            )

        prev_to_s = to_s
        change = [from_s, to_s]

        # msg：note 只存在 [code]note 格式裡
        #   有 action_code → 用原本代號
        #   無 action_code 但有 note → 用 USER_NOTE(100) 作為載體
        #   兩者都沒有 → msg=None
        action_code = entry.get("action_code")
        note = entry.get("note")
        if action_code is not None:
            effective_code = action_code
        elif note:
            effective_code = ActionCode.USER_NOTE
        else:
            effective_code = None

        if effective_code is not None:
            msg: str | None = f"[{effective_code}]{note}" if note else f"[{effective_code}]"
        else:
            msg = None

        result.append({"time": time_unix, "change": change, "msg": msg})
    return result


def compute_stats(raw_history: list[dict[str, Any]]) -> dict[str, Any]:
    """從原始 history 計算儀表板統計指標。

    **雙層狀態機架構說明**：

    番茄鐘使用主狀態機 + 次級狀態機的設計，兩者共用同一個 ``history`` 列表：

    - **主狀態機** 寫 ``IDLE(0) ↔ WORK(2) ↔ PAUSE(1)`` 的轉換事件。
      ``to_s == WORK(2)`` 只代表「進入工作大狀態」，其時間段通常極短（接近 0），不計為專注。
    - **次級狀態機** 在 WORK 期間寫 ``LEARNING(21) ↔ REST(22)`` 的轉換事件。
      ``to_s == LEARNING(21)`` 才是真正的倒計時專注段。

    範例（change 序列）::

        [0→2]   主機：啟動，進入 WORK（時長接近 0）
        [2→22]  次機：進入第一段 REST（短休息，不計入）
        [22→21] 次機：進入 LEARNING（25 min）← 計入專注
        [21→22] 次機：進入 REST（5 min，不計入）
        [22→21] 次機：進入 LEARNING（25 min）← 計入專注
        [21→0]  主機：正常結束

    Args:
        raw_history (list[dict[str, Any]]): 原始歷史記錄列表。

    Returns:
        dict[str, Any]: 包含以下欄位：
            - focus_minutes (float): 總專注分鐘（所有 LEARNING(21) 段的累計）
            - ai_pause_count (int): AI 自動暫停次數（代號 201=NOFACE、202=SLEEP）
            - user_pause_count (int): 用戶手動暫停次數（代號 102=USER_PAUSE）
    """
    focus_minutes = 0.0
    ai_pause_count = 0
    user_pause_count = 0

    for i, entry in enumerate(raw_history):
        _from_s, to_s = entry["change"]
        raw_msg: str = entry.get("msg") or ""

        # 計算本時間段的持續時長（最後一筆無下一條目，計 0）
        segment_duration = (
            raw_history[i + 1]["time"] - entry["time"]
            if i + 1 < len(raw_history)
            else 0.0
        )

        # 專注段判斷：
        #   - LEARNING(21)：次級狀態機的專注計時段（雙層模式的正常情況）
        #   - WORK(2)：主狀態機的工作段（純手動 PAUSE/RESUME 模式下無次機，
        #              此時 [0→2] 到 [2→1] 之間才是真正的專注段）
        #   兩者同時計算，雙層模式下 WORK(2) 段通常極短（接近 0），不影響統計
        if to_s in (PomodoroState.LEARNING, PomodoroState.WORK):
            focus_minutes += segment_duration / 60

        # 依操作代號分類事件（暫停類型統計）
        # 只讀取代號數字，不依賴 msg 文字
        m = _MSG_PATTERN.match(raw_msg)
        if m:
            code = int(m.group(1))
            if code in (201, 202):  # NOFACE / SLEEP
                ai_pause_count += 1
            elif code == 102:  # USER_PAUSE
                user_pause_count += 1

    return {
        "focus_minutes": round(focus_minutes, 2),
        "ai_pause_count": ai_pause_count,
        "user_pause_count": user_pause_count,
    }
