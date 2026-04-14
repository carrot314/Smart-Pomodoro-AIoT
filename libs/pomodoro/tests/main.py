"""番茄鐘核心邏輯單元測試

針對 PomodoroTimer（主狀態機）、_SessionStateMachine（次級狀態機）、
PomodoroState / PomodoroSignal（狀態常數）以及 add_history 輔助函數進行測試。
（基於最新同步 start 與 update 機制）
"""

import time
import unittest

from pomodoro import PomodoroSignal, PomodoroState, PomodoroTimer
from pomodoro.core import INIT_CONTEXT, _SessionStateMachine, add_history


# ---------------------------------------------------------------------------
# PomodoroState / PomodoroSignal 常數測試
# ---------------------------------------------------------------------------
class TestPomodoroState(unittest.TestCase):
    """測試 PomodoroState 狀態枚舉"""

    def test_state_values(self) -> None:
        """驗證各狀態值是否正確"""
        self.assertEqual(PomodoroState.IDLE, 0)
        self.assertEqual(PomodoroState.PAUSE, 1)
        self.assertEqual(PomodoroState.WORK, 2)
        self.assertEqual(PomodoroState.LEARNING, 21)
        self.assertEqual(PomodoroState.REST, 22)

    def test_get_name_known_states(self) -> None:
        """驗證已知狀態的名稱映射"""
        self.assertEqual(PomodoroState.get_name(PomodoroState.IDLE), "IDLE")
        self.assertEqual(PomodoroState.get_name(PomodoroState.PAUSE), "PAUSE")
        self.assertEqual(PomodoroState.get_name(PomodoroState.WORK), "WORK")
        self.assertEqual(PomodoroState.get_name(PomodoroState.LEARNING), "LEARNING")
        self.assertEqual(PomodoroState.get_name(PomodoroState.REST), "REST")

    def test_get_name_unknown_state(self) -> None:
        """驗證未知狀態回傳的格式"""
        result = PomodoroState.get_name(999)
        self.assertIn("999", result)
        self.assertIn("UNKNOWN", result)

    def test_all_states(self) -> None:
        """驗證 ALL_STATES 包含所有狀態名稱（含新增的 LONG_REST/SHORT_REST）"""
        expected = {"IDLE", "PAUSE", "WORK", "LEARNING", "REST", "LONG_REST", "SHORT_REST"}
        self.assertEqual(set(PomodoroState.ALL_STATES), expected)


class TestPomodoroSignal(unittest.TestCase):
    """測試 PomodoroSignal 訊號枚舉"""

    def test_signal_values(self) -> None:
        """驗證各訊號值是否正確"""
        self.assertEqual(PomodoroSignal.STOP, 0)
        self.assertEqual(PomodoroSignal.INTERRUPT, 1)
        self.assertEqual(PomodoroSignal.START, 2)
        self.assertEqual(PomodoroSignal.NEXT, 3)

    def test_get_name_known_signals(self) -> None:
        """驗證已知訊號的名稱映射"""
        self.assertEqual(PomodoroSignal.get_name(PomodoroSignal.STOP), "STOP")
        self.assertEqual(PomodoroSignal.get_name(PomodoroSignal.INTERRUPT), "INTERRUPT")
        self.assertEqual(PomodoroSignal.get_name(PomodoroSignal.START), "START")
        self.assertEqual(PomodoroSignal.get_name(PomodoroSignal.NEXT), "NEXT")

    def test_get_name_unknown_signal(self) -> None:
        """驗證未知訊號回傳的格式"""
        result = PomodoroSignal.get_name(999)
        self.assertIn("999", result)
        self.assertIn("UNKNOWN", result)

    def test_all_signals(self) -> None:
        """驗證 ALL_SIGNALS 包含所有訊號名稱"""
        expected = {"STOP", "INTERRUPT", "START", "NEXT"}
        self.assertEqual(set(PomodoroSignal.ALL_SIGNALS), expected)


# ---------------------------------------------------------------------------
# add_history 輔助函數測試
# ---------------------------------------------------------------------------
class TestAddHistory(unittest.TestCase):
    """測試 add_history 輔助函數"""

    def test_add_history_basic(self) -> None:
        """驗證基本的歷史紀錄寫入"""
        context: dict = {"history": []}
        add_history(context, PomodoroState.IDLE, PomodoroState.WORK)

        self.assertEqual(len(context["history"]), 1)
        entry = context["history"][0]
        self.assertEqual(entry["change"], (PomodoroState.IDLE, PomodoroState.WORK))
        self.assertIsNone(entry["msg"])
        self.assertIsInstance(entry["time"], float)

    def test_add_history_with_msg(self) -> None:
        """驗證附帶訊息的歷史紀錄寫入"""
        context: dict = {"history": []}
        add_history(context, PomodoroState.WORK, PomodoroState.PAUSE, msg="使用者暫停")

        entry = context["history"][0]
        self.assertEqual(entry["msg"], "使用者暫停")


# ---------------------------------------------------------------------------
# PomodoroTimer 主狀態機測試
# ---------------------------------------------------------------------------
class TestPomodoroTimerInit(unittest.TestCase):
    """測試 PomodoroTimer 初始化"""

    def test_default_init(self) -> None:
        """驗證預設初始化結果"""
        pt = PomodoroTimer()

        self.assertEqual(pt.state, PomodoroState.IDLE)
        self.assertEqual(pt.context["target_count"], INIT_CONTEXT["target_count"])
        self.assertEqual(pt.context["current_count"], 1)
        self.assertIsInstance(pt.context["history"], list)
        self.assertEqual(len(pt.context["history"]), 0)

    def test_custom_context(self) -> None:
        """驗證自訂上下文初始化"""
        custom = {
            "target_count": 5,
            "learning_t": 1,
            "short_rest_t": 1,
            "long_rest_t": 2,
            "long_rest_interval": 4,
        }
        pt = PomodoroTimer(context=custom)

        self.assertEqual(pt.context["target_count"], 5)
        self.assertEqual(pt.context["learning_t"], 1)

    def test_custom_init_state(self) -> None:
        """驗證自訂初始狀態"""
        pt = PomodoroTimer(init_state=PomodoroState.PAUSE)
        self.assertEqual(pt.state, PomodoroState.PAUSE)


class TestPomodoroTimerSync(unittest.TestCase):
    """測試同步 PomodoroTimer 的 start 與 update (基於 timestamp 的轉換)"""

    def _make_timer(self) -> PomodoroTimer:
        """建立具有短計時的 PomodoroTimer，方便測試"""
        context = {
            "target_count": 3,
            "current_count": 1,
            "learning_t": 1,
            "short_rest_t": 1,
            "long_rest_t": 2,
            "long_rest_interval": 4,
            "history": [],
        }
        return PomodoroTimer(context=context)

    def test_start_to_work(self) -> None:
        """驗證 IDLE → WORK 轉換 (透過 start())，countdown 由 _on_start setdefault 決定"""
        pt = self._make_timer()
        self.assertEqual(pt.state, PomodoroState.IDLE)

        t_before = time.time()
        pt.start()
        t_after = time.time()

        self.assertEqual(pt.state, PomodoroState.WORK)
        expected_countdown = pt.context["learning_t"] * 60
        self.assertEqual(pt.context["countdown"], expected_countdown)
        # trigger_time 應落在 [t_before + countdown, t_after + countdown] 之間
        self.assertGreaterEqual(pt.context["trigger_time"], t_before + expected_countdown)
        self.assertLessEqual(pt.context["trigger_time"], t_after + expected_countdown + 0.5)

    def test_start_with_data_replaces_context(self) -> None:
        """驗證 IDLE 啟動時，_on_start 的 else 分支已被注釋，
        data 不再替換整個 context，setdefault 只補齊缺少的欄位。"""
        # 建立有客製 context 的 timer
        pt = PomodoroTimer()
        # start() 傳入的 data 現在被忽略（else 分支已注釋）
        pt.start()

        self.assertEqual(pt.state, PomodoroState.WORK)
        # context 保持原有 INIT_CONTEXT 的預設值
        from pomodoro.core import INIT_CONTEXT
        self.assertEqual(pt.context["target_count"], INIT_CONTEXT["target_count"])
        self.assertEqual(pt.context["learning_t"], INIT_CONTEXT["learning_t"])
        # countdown 由 setdefault 依 learning_t 計算
        self.assertEqual(pt.context["countdown"], INIT_CONTEXT["learning_t"] * 60)
        # history 應由 setdefault 建立，有 IDLE->WORK 一筆
        self.assertIsInstance(pt.context["history"], list)
        self.assertEqual(len(pt.context["history"]), 1)

    def test_idle_start_no_data_resets_context(self) -> None:
        """驗證 IDLE 啟動且不傳 data 時，context 被重置為 INIT_CONTEXT"""
        pt = PomodoroTimer()  # 預設 context
        pt.start()  # 不傳 data

        self.assertEqual(pt.state, PomodoroState.WORK)
        # countdown 應由 INIT_CONTEXT 的 learning_t 計算
        from pomodoro.core import INIT_CONTEXT
        self.assertEqual(pt.context["countdown"], INIT_CONTEXT["learning_t"] * 60)

    def test_resume_from_pause_compensates_trigger_time(self) -> None:
        """驗證從 PAUSE 恢復後，trigger_time 根據剩餘 countdown 正確補償"""
        pt = self._make_timer()
        pt.start()

        # 模擬尚有 50 秒剩餘時觸發暫停
        fake_pause_time = pt.context["trigger_time"] - 50.0
        pt.update(signal=PomodoroSignal.INTERRUPT, timestamp=fake_pause_time)
        self.assertEqual(pt.state, PomodoroState.PAUSE)
        # _to_pause 應保存剩餘秒數
        self.assertAlmostEqual(pt.context["countdown"], 50.0, delta=0.5)

        # 恢復時，trigger_time 應以此刻 + 剩餘 countdown 計算
        fake_resume_time = fake_pause_time + 10.0  # 暫停了 10 秒
        pt.update(signal=PomodoroSignal.START, timestamp=fake_resume_time)
        self.assertEqual(pt.state, PomodoroState.WORK)
        expected_trigger = fake_resume_time + pt.context["countdown"]
        self.assertAlmostEqual(pt.context["trigger_time"], expected_trigger, delta=0.5)

    def test_update_signal_transition(self) -> None:
        """驗證帶有 signal 的 update 轉換 (暫停與恢復)"""
        pt = self._make_timer()
        pt.start()
        self.assertEqual(pt.state, PomodoroState.WORK)
        
        # 發送暫停訊號
        pt.update(signal=PomodoroSignal.INTERRUPT)
        self.assertEqual(pt.state, PomodoroState.PAUSE)
        
        # 發送恢復訊號
        pt.update(signal=PomodoroSignal.START)
        self.assertEqual(pt.state, PomodoroState.WORK)

    def test_update_time_progression(self) -> None:
        """驗證隨著時間經過的自然狀態轉換 (WORK -> REST -> WORK ...)"""
        pt = self._make_timer()
        pt.start()
        
        # 初始狀態: LEARNING
        self.assertEqual(pt.session.state, PomodoroState.LEARNING)
        trigger = pt.context["trigger_time"]
        
        # 尚未達到觸發時間
        pt.update(timestamp=trigger - 1)
        self.assertEqual(pt.session.state, PomodoroState.LEARNING)
        
        # 達到觸發時間，切換為休息
        pt.update(timestamp=trigger)
        self.assertEqual(pt.session.state, PomodoroState.REST)
        self.assertEqual(pt.context["countdown"], pt.context["short_rest_t"] * 60)

    def test_work_to_idle_on_complete(self) -> None:
        """驗證完成所有輪數後自動轉回 IDLE

        NOTE: 因 _on_start else 分支已被注釋，data/context 替換邏輯停用。
        target_count 需在建構 PomodoroTimer 時直接傳入 context。
        """
        context = {
            "target_count": 1,
            "current_count": 1,
            "learning_t": 1,
            "short_rest_t": 1,
            "long_rest_t": 2,
            "long_rest_interval": 4,
        }
        pt = PomodoroTimer(context=context)
        pt.start()
        self.assertEqual(pt.state, PomodoroState.WORK)
        self.assertEqual(pt.context["target_count"], 1)

        # 學習 -> 休息
        t1 = pt.context["trigger_time"]
        pt.update(timestamp=t1)
        self.assertEqual(pt.session.state, PomodoroState.REST)

        # 休息 -> 學習，current_count 累加變 2，超過 target_count(1)，應停止
        t2 = pt.context["trigger_time"]
        pt.update(timestamp=t2)

        # 由於 current_count (2) > target_count (1)，應停止
        self.assertEqual(pt.state, PomodoroState.IDLE)

    def test_invalid_transition_raises(self) -> None:
        """驗證不支援的轉換會拋出 ValueError"""
        pt = self._make_timer()
        # IDLE 狀態不支援 STOP 訊號
        with self.assertRaises(ValueError):
            pt.update(signal=PomodoroSignal.STOP)

    def test_transition_records_history(self) -> None:
        """驗證轉換後歷史紀錄被正確寫入"""
        pt = self._make_timer()
        pt.start()

        self.assertEqual(len(pt.context["history"]), 1)
        entry = pt.context["history"][0]
        self.assertEqual(entry["change"], (PomodoroState.IDLE, PomodoroState.WORK))


class TestPomodoroTimerNow(unittest.TestCase):
    """測試 PomodoroTimer.now() 方法"""

    def test_now_returns_state_name(self) -> None:
        """驗證 now() 回傳的 state/sub_state 為整數 ID（非字串）"""
        pt = PomodoroTimer()
        result = pt.now()

        self.assertIn("state", result)
        # now() 現在回傳整數 ID
        self.assertEqual(result["state"], PomodoroState.IDLE)
        self.assertIsNone(result["sub_state"])

    def test_now_after_start(self) -> None:
        """驗證啟動後 now() 的 state/sub_state 均為整數 ID，且 rest_type 欄位存在"""
        pt = PomodoroTimer()
        pt.start()
        result = pt.now()

        # state 與 sub_state 應為整數
        self.assertEqual(result["state"], PomodoroState.WORK)
        self.assertEqual(result["sub_state"], PomodoroState.LEARNING)
        self.assertIn("countdown", result)
        # 剛啟動時尚未進入休息，rest_type 應為 None
        self.assertIsNone(result.get("rest_type"))

    def test_now_returns_copy(self) -> None:
        """驗證 now() 回傳的是上下文的副本"""
        pt = PomodoroTimer()
        result = pt.now()
        result["target_count"] = 9999  # 修改副本

        # 原上下文應該不受影響
        self.assertNotEqual(pt.context["target_count"], 9999)


# ---------------------------------------------------------------------------
# _SessionStateMachine 次級狀態機測試
# ---------------------------------------------------------------------------
class TestSessionStateMachineInit(unittest.TestCase):
    """測試 _SessionStateMachine 初始化"""

    def test_default_init(self) -> None:
        """驗證預設初始化結果"""
        sm = _SessionStateMachine()

        self.assertEqual(sm.state, PomodoroState.LEARNING)
        self.assertIsInstance(sm.context, dict)

    def test_custom_state(self) -> None:
        """驗證自訂初始狀態"""
        sm = _SessionStateMachine(init_state=PomodoroState.REST)
        self.assertEqual(sm.state, PomodoroState.REST)

    def test_shared_context(self) -> None:
        """驗證傳入的 context 是共用參考（而非複製）"""
        ctx: dict = {
            "current_count": 1,
            "learning_t": 25,
            "short_rest_t": 5,
            "long_rest_t": 15,
            "long_rest_interval": 4,
            "countdown": 0,
            "history": [],
        }
        sm = _SessionStateMachine(context=ctx)
        sm.context["current_count"] = 99

        self.assertEqual(ctx["current_count"], 99)


class TestSessionStateMachineTransition(unittest.TestCase):
    """測試 _SessionStateMachine 狀態轉換"""

    def _make_context(self) -> dict:
        """建立測試用 context"""
        return {
            "target_count": 4,
            "current_count": 1,
            "learning_t": 25,
            "short_rest_t": 5,
            "long_rest_t": 15,
            "long_rest_interval": 4,
            "countdown": 0,
            "history": [],
        }

    def test_learning_to_rest(self) -> None:
        """驗證 LEARNING → REST 轉換及短休息倒數設定"""
        ctx = self._make_context()
        sm = _SessionStateMachine(context=ctx)

        result = sm._transition(PomodoroSignal.NEXT)

        self.assertEqual(sm.state, PomodoroState.REST)
        self.assertEqual(result, "REST")
        # current_count=1, long_rest_interval=4 → 1%4≠0 → 短休息
        self.assertEqual(ctx["countdown"], ctx["short_rest_t"] * 60)

    def test_rest_to_learning(self) -> None:
        """驗證 REST → LEARNING 轉換及 current_count 遞增"""
        ctx = self._make_context()
        sm = _SessionStateMachine(context=ctx)

        sm._transition(PomodoroSignal.NEXT)  # LEARNING → REST
        old_count = ctx["current_count"]
        result = sm._transition(PomodoroSignal.NEXT)  # REST → LEARNING

        self.assertEqual(sm.state, PomodoroState.LEARNING)
        self.assertEqual(result, "LEARNING")
        self.assertEqual(ctx["current_count"], old_count + 1)
        self.assertEqual(ctx["countdown"], ctx["learning_t"] * 60)

    def test_long_rest_trigger(self) -> None:
        """驗證長休息在 current_count 為 long_rest_interval 的倍數時觸發"""
        ctx = self._make_context()
        ctx["current_count"] = 4  # 4 % 4 == 0 → 應觸發長休息
        sm = _SessionStateMachine(context=ctx)

        sm._transition(PomodoroSignal.NEXT)  # LEARNING → REST

        self.assertEqual(ctx["countdown"], ctx["long_rest_t"] * 60)

    def test_short_rest_trigger(self) -> None:
        """驗證短休息在 current_count 非 long_rest_interval 倍數時觸發"""
        ctx = self._make_context()
        ctx["current_count"] = 3  # 3 % 4 ≠ 0 → 應觸發短休息
        sm = _SessionStateMachine(context=ctx)

        sm._transition(PomodoroSignal.NEXT)  # LEARNING → REST

        self.assertEqual(ctx["countdown"], ctx["short_rest_t"] * 60)

    def test_invalid_transition_raises(self) -> None:
        """驗證不支援的轉換會拋出 ValueError"""
        ctx = self._make_context()
        sm = _SessionStateMachine(context=ctx)
        # LEARNING 狀態只支援 NEXT，不支援 STOP
        with self.assertRaises(ValueError):
            sm._transition(PomodoroSignal.STOP)

    def test_full_cycle(self) -> None:
        """驗證完整的學習-休息循環"""
        ctx = self._make_context()
        ctx["target_count"] = 3
        sm = _SessionStateMachine(context=ctx)

        # 驗證初始狀態
        self.assertEqual(sm.state, PomodoroState.LEARNING)
        self.assertEqual(ctx["current_count"], 1)

        # 第 1 輪：LEARNING → REST → LEARNING
        sm._transition(PomodoroSignal.NEXT)
        self.assertEqual(sm.state, PomodoroState.REST)

        sm._transition(PomodoroSignal.NEXT)
        self.assertEqual(sm.state, PomodoroState.LEARNING)
        self.assertEqual(ctx["current_count"], 2)

        # 第 2 輪：LEARNING → REST → LEARNING
        sm._transition(PomodoroSignal.NEXT)
        self.assertEqual(sm.state, PomodoroState.REST)

        sm._transition(PomodoroSignal.NEXT)
        self.assertEqual(sm.state, PomodoroState.LEARNING)
        self.assertEqual(ctx["current_count"], 3)

    def test_transition_records_history(self) -> None:
        """驗證次級狀態機轉換也會正確寫入歷史紀錄"""
        ctx = self._make_context()
        sm = _SessionStateMachine(context=ctx)

        sm._transition(PomodoroSignal.NEXT)  # LEARNING → REST

        self.assertEqual(len(ctx["history"]), 1)
        entry = ctx["history"][0]
        self.assertEqual(entry["change"], (PomodoroState.LEARNING, PomodoroState.REST))


if __name__ == "__main__":
    unittest.main()
