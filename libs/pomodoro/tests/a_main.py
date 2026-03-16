"""番茄鐘核心邏輯單元測試

針對 PomodoroTimer（主狀態機）、_SessionStateMachine（次級狀態機）、
PomodoroState / PomodoroSignal（狀態常數）以及 add_history 輔助函數進行測試。
"""

import asyncio
import unittest
from unittest.mock import AsyncMock, patch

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
        """驗證 ALL_STATES 包含所有狀態名稱"""
        expected = {"IDLE", "PAUSE", "WORK", "LEARNING", "REST"}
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

    def test_add_history_multiple(self) -> None:
        """驗證多筆歷史紀錄的累積"""
        context: dict = {"history": []}
        add_history(context, PomodoroState.IDLE, PomodoroState.WORK)
        add_history(context, PomodoroState.WORK, PomodoroState.PAUSE)
        add_history(context, PomodoroState.PAUSE, PomodoroState.WORK)

        self.assertEqual(len(context["history"]), 3)
        # 確認時間順序遞增
        times = [e["time"] for e in context["history"]]
        self.assertEqual(times, sorted(times))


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
        self.assertIsNotNone(pt.context["start_time"])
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


class TestPomodoroTimerTransition(unittest.TestCase):
    """測試 PomodoroTimer 狀態轉換"""

    def _make_timer(self) -> PomodoroTimer:
        """建立具有短計時的 PomodoroTimer，方便測試"""
        context = {
            "start_time": None,
            "target_count": 3,
            "current_count": 1,
            "learning_t": 1,
            "short_rest_t": 1,
            "long_rest_t": 2,
            "long_rest_interval": 4,
            "countdown": 0,
            "history": [],
        }
        return PomodoroTimer(context=context)

    def test_idle_to_work(self) -> None:
        """驗證 IDLE → WORK 轉換"""
        pt = self._make_timer()
        self.assertEqual(pt.state, PomodoroState.IDLE)

        pt._transition(PomodoroSignal.START)
        self.assertEqual(pt.state, PomodoroState.WORK)
        # countdown 應設定為 learning_t * 60
        self.assertEqual(pt.context["countdown"], pt.context["learning_t"] * 60)

    def test_work_to_pause(self) -> None:
        """驗證 WORK → PAUSE 轉換"""
        pt = self._make_timer()
        pt._transition(PomodoroSignal.START)  # IDLE → WORK
        pt._transition(PomodoroSignal.INTERRUPT)  # WORK → PAUSE

        self.assertEqual(pt.state, PomodoroState.PAUSE)

    def test_pause_to_work(self) -> None:
        """驗證 PAUSE → WORK (再啟動) 轉換"""
        pt = self._make_timer()
        pt._transition(PomodoroSignal.START)  # IDLE → WORK
        pt._transition(PomodoroSignal.INTERRUPT)  # WORK → PAUSE
        pt._transition(PomodoroSignal.START)  # PAUSE → WORK

        self.assertEqual(pt.state, PomodoroState.WORK)

    def test_work_to_idle(self) -> None:
        """驗證 WORK → IDLE (停止) 轉換"""
        pt = self._make_timer()
        pt._transition(PomodoroSignal.START)  # IDLE → WORK
        pt._transition(PomodoroSignal.STOP)  # WORK → IDLE

        self.assertEqual(pt.state, PomodoroState.IDLE)

    def test_pause_to_idle(self) -> None:
        """驗證 PAUSE → IDLE (停止) 轉換"""
        pt = self._make_timer()
        pt._transition(PomodoroSignal.START)  # IDLE → WORK
        pt._transition(PomodoroSignal.INTERRUPT)  # WORK → PAUSE
        pt._transition(PomodoroSignal.STOP)  # PAUSE → IDLE

        self.assertEqual(pt.state, PomodoroState.IDLE)

    def test_invalid_transition_raises(self) -> None:
        """驗證不支援的轉換會拋出 ValueError"""
        pt = self._make_timer()
        # IDLE 狀態不支援 STOP 訊號
        with self.assertRaises(ValueError):
            pt._transition(PomodoroSignal.STOP)

    def test_transition_records_history(self) -> None:
        """驗證轉換後歷史紀錄被正確寫入"""
        pt = self._make_timer()
        pt._transition(PomodoroSignal.START)

        self.assertEqual(len(pt.context["history"]), 1)
        entry = pt.context["history"][0]
        self.assertEqual(entry["change"], (PomodoroState.IDLE, PomodoroState.WORK))


class TestPomodoroTimerNow(unittest.TestCase):
    """測試 PomodoroTimer.now() 方法"""

    def test_now_returns_state_name(self) -> None:
        """驗證 now() 回傳包含狀態名稱的字典"""
        pt = PomodoroTimer()
        result = pt.now()

        self.assertIn("state", result)
        self.assertEqual(result["state"], "IDLE")

    def test_now_after_start(self) -> None:
        """驗證啟動後 now() 狀態為 WORK"""
        pt = PomodoroTimer()
        pt._transition(PomodoroSignal.START)
        result = pt.now()

        self.assertEqual(result["state"], "WORK")

    def test_now_returns_copy(self) -> None:
        """驗證 now() 回傳的是上下文的副本"""
        pt = PomodoroTimer()
        result = pt.now()
        result["target_count"] = 9999  # 修改副本

        # 原上下文應該不受影響
        self.assertNotEqual(pt.context["target_count"], 9999)


class TestPomodoroTimerSendEvent(unittest.TestCase):
    """測試 PomodoroTimer.send_event() 非同步事件接口"""

    def test_send_event_enqueues(self) -> None:
        """驗證 send_event 將事件放入佇列"""
        pt = PomodoroTimer()

        async def _run() -> None:
            await pt.send_event(PomodoroSignal.START, "test_msg")  # pyright: ignore[reportArgumentType]

        asyncio.run(_run())

        self.assertFalse(pt.event_queue.empty())
        event, msg = pt.event_queue.get_nowait()
        self.assertEqual(event, PomodoroSignal.START)
        self.assertEqual(msg, "test_msg")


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
            "start_time": None,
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

        result = sm.transition(PomodoroSignal.NEXT)

        self.assertEqual(sm.state, PomodoroState.REST)
        self.assertEqual(result, "REST")
        # current_count=1, long_rest_interval=4 → 1%4≠0 → 短休息
        self.assertEqual(ctx["countdown"], ctx["short_rest_t"] * 60)

    def test_rest_to_learning(self) -> None:
        """驗證 REST → LEARNING 轉換及 current_count 遞增"""
        ctx = self._make_context()
        sm = _SessionStateMachine(context=ctx)

        sm.transition(PomodoroSignal.NEXT)  # LEARNING → REST
        old_count = ctx["current_count"]
        result = sm.transition(PomodoroSignal.NEXT)  # REST → LEARNING

        self.assertEqual(sm.state, PomodoroState.LEARNING)
        self.assertEqual(result, "LEARNING")
        self.assertEqual(ctx["current_count"], old_count + 1)
        self.assertEqual(ctx["countdown"], ctx["learning_t"] * 60)

    def test_long_rest_trigger(self) -> None:
        """驗證長休息在 current_count 為 long_rest_interval 的倍數時觸發"""
        ctx = self._make_context()
        ctx["current_count"] = 4  # 4 % 4 == 0 → 應觸發長休息
        sm = _SessionStateMachine(context=ctx)

        sm.transition(PomodoroSignal.NEXT)  # LEARNING → REST

        self.assertEqual(ctx["countdown"], ctx["long_rest_t"] * 60)

    def test_short_rest_trigger(self) -> None:
        """驗證短休息在 current_count 非 long_rest_interval 倍數時觸發"""
        ctx = self._make_context()
        ctx["current_count"] = 3  # 3 % 4 ≠ 0 → 應觸發短休息
        sm = _SessionStateMachine(context=ctx)

        sm.transition(PomodoroSignal.NEXT)  # LEARNING → REST

        self.assertEqual(ctx["countdown"], ctx["short_rest_t"] * 60)

    def test_invalid_transition_raises(self) -> None:
        """驗證不支援的轉換會拋出 ValueError"""
        ctx = self._make_context()
        sm = _SessionStateMachine(context=ctx)
        # LEARNING 狀態只支援 NEXT，不支援 STOP
        with self.assertRaises(ValueError):
            sm.transition(PomodoroSignal.STOP)

    def test_full_cycle(self) -> None:
        """驗證完整的學習-休息循環"""
        ctx = self._make_context()
        ctx["target_count"] = 3
        sm = _SessionStateMachine(context=ctx)

        # 驗證初始狀態
        self.assertEqual(sm.state, PomodoroState.LEARNING)
        self.assertEqual(ctx["current_count"], 1)

        # 第 1 輪：LEARNING → REST → LEARNING
        sm.transition(PomodoroSignal.NEXT)
        self.assertEqual(sm.state, PomodoroState.REST)

        sm.transition(PomodoroSignal.NEXT)
        self.assertEqual(sm.state, PomodoroState.LEARNING)
        self.assertEqual(ctx["current_count"], 2)

        # 第 2 輪：LEARNING → REST → LEARNING
        sm.transition(PomodoroSignal.NEXT)
        self.assertEqual(sm.state, PomodoroState.REST)

        sm.transition(PomodoroSignal.NEXT)
        self.assertEqual(sm.state, PomodoroState.LEARNING)
        self.assertEqual(ctx["current_count"], 3)

    def test_transition_records_history(self) -> None:
        """驗證次級狀態機轉換也會正確寫入歷史紀錄"""
        ctx = self._make_context()
        sm = _SessionStateMachine(context=ctx)

        sm.transition(PomodoroSignal.NEXT)  # LEARNING → REST

        self.assertEqual(len(ctx["history"]), 1)
        entry = ctx["history"][0]
        self.assertEqual(entry["change"], (PomodoroState.LEARNING, PomodoroState.REST))


# ---------------------------------------------------------------------------
# PomodoroTimer.start() 非同步整合測試
# ---------------------------------------------------------------------------
class TestPomodoroTimerStartAsync(unittest.TestCase):
    """測試 PomodoroTimer.start() 的非同步執行流程"""

    def test_start_completes_all_cycles(self) -> None:
        """驗證 start() 能完成所有番茄鐘循環並回到 IDLE"""
        context = {
            "start_time": None,
            "target_count": 3,
            "current_count": 1,
            "learning_t": 0,   # 使用 0 分鐘以加速測試
            "short_rest_t": 0,
            "long_rest_t": 0,
            "long_rest_interval": 4,
            "countdown": 0,
            "history": [],
        }
        pt = PomodoroTimer(context=context)

        # 使用 mock 讓 asyncio.sleep 不實際等待
        with patch("pomodoro.core.asyncio.sleep", new_callable=AsyncMock):
            asyncio.run(pt.astart())

        # start() 完成後應回到 IDLE
        self.assertEqual(pt.state, PomodoroState.IDLE)
        # 歷史紀錄中應包含多次轉換
        self.assertGreater(len(pt.context["history"]), 0)

    def test_start_with_interrupt(self) -> None:
        """驗證在 start() 執行中發送 INTERRUPT 會轉到 PAUSE"""
        context = {
            "start_time": None,
            "target_count": 5,
            "current_count": 1,
            "learning_t": 1,
            "short_rest_t": 1,
            "long_rest_t": 2,
            "long_rest_interval": 4,
            "countdown": 60,
            "history": [],
        }
        pt = PomodoroTimer(context=context)

        async def _run() -> None:
            # 先將 INTERRUPT 事件放入佇列
            await pt.send_event(PomodoroSignal.INTERRUPT)  # pyright: ignore[reportArgumentType]
            # start() 會在第一次迴圈讀到 INTERRUPT 後轉為 PAUSE，迴圈因 state != WORK 而結束
            await pt.astart()

        asyncio.run(_run())

        # 經過 START → WORK → INTERRUPT → PAUSE，迴圈結束
        self.assertEqual(pt.state, PomodoroState.PAUSE)


if __name__ == "__main__":
    unittest.main()
