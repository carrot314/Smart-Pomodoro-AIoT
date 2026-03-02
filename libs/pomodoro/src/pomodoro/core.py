"""core.py 存放狀態機邏輯

本模組內含負責處理番茄鐘各個階段的核心狀態機，
包含主狀態機 (PomodoroTimer) 和次級狀態機 (_SessionStateMachine)。
"""

import asyncio
import time

from .states import PomodoroSignal, PomodoroState

# 初始番茄鐘的上下文屬性定義
INIT_CONTEXT = {
    "start_time": time.time(),
    "target_count": 4,
    "current_count": 1,
    "learning_t": 25,
    "short_rest_t": 5,
    "long_rest_t": 15,
    "long_rest_interval": 4,
    "countdown": 0,
    "history": [],
    "last_action": None,
}


# 主狀態機
class PomodoroTimer:
    """番茄鐘主狀態機

    負責處理最上層的工作、暫停、空閒等狀態邏輯控制，並接受外部事件驅動。
    """

    def __init__(
        self, init_state: int | None = None, context: dict | None = None
    ) -> None:
        """初始化主狀態機。

        Args:
            init_state (int | None): 初始狀態，如果未提供則預設為 PomodoroState.IDLE。
            context (dict | None): 初始上下文儲存資料，若未提供則複製 INIT_CONTEXT。

        Returns:
            None
        """
        self.state = PomodoroState.IDLE if init_state is None else init_state
        # TODO: 狀態轉換規則中的 action 有時是函式，有時是字串 (如 "stop", "interrupt")
        # 後續調用 action(data) 會發生 TypeError，需調整規則設計或檢查 action 型別
        self.rules = {
            PomodoroState.IDLE: {
                PomodoroSignal.START: (PomodoroState.WORK, self._on_start),
                # PomodoroSignal.STOP: (PomodoroState.IDLE,), 結束運行
            },
            PomodoroState.WORK: {
                PomodoroSignal.STOP: (PomodoroState.IDLE, "stop"),
                PomodoroSignal.INTERRUPT: (PomodoroState.PAUSE, "interrupt"),
            },
            PomodoroState.PAUSE: {
                PomodoroSignal.START: (PomodoroState.WORK, self._on_start),
                PomodoroSignal.STOP: (PomodoroState.IDLE, "stop"),
            },
        }
        if context is not None:
            self.context = context
        else:
            self.context = INIT_CONTEXT.copy()
        self.event_queue = asyncio.Queue()  # 用來接收外部事件的通道

    # 提供給外部程序呼叫的接口，用來傳遞事件 (信息)
    async def send_event(self, event: PomodoroSignal, msg: str | None = None) -> None:
        """提供外部將事件推送至主狀態機的接口。

        Args:
            event (PomodoroSignal): 觸發事件的訊號。
            msg (str | None): 與事件相關聯的額外資料。

        Returns:
            None
        """
        await self.event_queue.put((event, msg))
        # TODO: 使用標準庫 logging 模組替代 print，以便統一管理日誌輸出
        print(f"[事件發送] 已將事件 '{event}' 送入狀態機")

    async def start(self, data: dict | None = None) -> None:
        """啟動主狀態機的非同步輪詢迴圈。

        持續監聽並提取 event_queue，若無事件則執行倒數計時，倒數完畢自動送出 NEXT 事件至次級狀態機。

        Args:
            data (dict | None): 啟動時附帶的初始資料。

        Returns:
            None
        """
        self._transition(PomodoroSignal.START, data)
        session = _SessionStateMachine(context=self.context)
        while self.state == PomodoroState.WORK:
            # TODO: 使用 asyncio.wait_for(..., timeout=1) 替代 get_nowait() 和 sleep(1) 的輪詢，
            # 提升效能和響應時間
            try:
                # 嘗試拿取事件
                signal, msg = self.event_queue.get_nowait()
                # --- 有收到事件的處理邏輯 ---
                self._transition(signal, data)
                self.event_queue.task_done()
            except asyncio.QueueEmpty:
                # 沒有收到事件，則進行計時
                await asyncio.sleep(1)
                self.context["countdown"] -= 1
                if self.context["countdown"] <= 0:
                    session.transition(PomodoroSignal.NEXT, data)

    def _transition(self, signal: int, data: dict | None = None) -> None:
        """執行主狀態機的狀態轉換與歷史紀錄寫入。

        Args:
            signal (int): 觸發轉換的訊號。
            data (dict | None): 傳遞給轉換動作的資料。

        Returns:
            None

        Raises:
            KeyError: 如果目前狀態下不支援傳入的訊號轉換 (當 signal 不在目前狀態的 rules 字典內)。
        """
        # TODO: 加入 KeyError 的處理邏輯，當 signal 不支援時進行適當防呆
        state, action = self.rules[self.state][signal]
        try:
            # TODO: 在這裡呼叫 action(data) 若 action 為字串常數會引發 TypeError，
            # 須針對 action 型別防呆與處理
            action(data)
            self.state = state
            self.context["history"].append(
                {
                    "time": time.time(),
                    "msg": str(PomodoroSignal.get_name(signal)),
                }
            )
        except Exception as e:
            # TODO: 改用 logging.error 處理異常日誌
            print(e)

    def _on_start(self, data: dict | None) -> None:
        """內部呼叫用以處理 START 訊號時更新狀態。

        Args:
            data (dict | None): 更新配置用的參數。

        Returns:
            None
        """
        if data is not None:
            # TODO: 確認此處字典聯集操作 (|=) 符合預期，或是用 update() 相容較舊版本之 Python
            self.context |= data
        self.context["start_time"] = time.time()
        self.context["countdown"] = self.context["learning_t"] * 60


# 次級狀態機
class _SessionStateMachine:
    """次級狀態機

    負責處理番茄鐘工作期間內部輪轉：包含學習中和休息中的狀態處理。
    """

    def __init__(
        self, init_state: int | None = None, context: dict | None = None
    ) -> None:
        """初始化次級狀態機。

        Args:
            init_state (int | None): 初始狀態，如果未提供則預設為 PomodoroState.LEARNING。
            context (dict | None): 本次番茄鐘任務的上下文儲存資料。

        Returns:
            None
        """
        self.state = PomodoroState.LEARNING if init_state is None else init_state
        self.rules = {
            PomodoroState.LEARNING: {
                PomodoroSignal.NEXT: (PomodoroState.REST, self._to_rest),
            },
            PomodoroState.REST: {
                PomodoroSignal.NEXT: (PomodoroState.LEARNING, self._to_learning),
            },
        }
        if context is not None:
            self.context = context
        else:
            self.context = INIT_CONTEXT.copy()
        self.event_queue = asyncio.Queue()  # 用來接收外部事件的通道

    # 提供給外部程序呼叫的接口，用來傳遞事件 (信息)
    async def send_event(self, event_name: str, data: dict | None = None) -> None:
        """供外部傳送事件至次級狀態機以觸發轉換的接口。

        Args:
            event_name (str): 觸發事件的名稱。
            data (dict | None): 與事件關聯的資料。

        Returns:
            None
        """
        await self.event_queue.put({"name": event_name, "data": data})
        # TODO: 可考慮替換為標準庫 logging 模組
        print(f"[事件發送] 已將事件 '{event_name}' 送入狀態機")

    # TODO: 考慮清理無用的已註解程式碼，或恢復使其能被使用
    # async def session_stop(self, data=None):
    #     await asyncio.sleep(1)
    #     self.context["countdown"] -= 1
    #     if self.context["countdown"] <= 0:
    #         self._transition(PomodoroSignal.NEXT, data)

    def transition(self, signal: int, data: dict | None = None) -> str | None:
        """執行次級狀態機的狀態轉換。

        Args:
            signal (int): 觸發轉換的目標訊號。
            data (dict | None): 傳遞給轉換過程的資料。

        Returns:
            str | None: 成功轉換後該狀態的名稱，若發生異常則返回 None。

        Raises:
            KeyError: 在不可轉換的狀態嘗試傳入特定訊號時。
        """
        # TODO: 處理若是未註冊的訊號發生的 KeyError 防呆機制
        state, action = self.rules[self.state][signal]
        try:
            action(data)
            self.state = state
            add_history(self.context, self.state)
            return PomodoroState.get_name(self.state)
        except Exception as e:
            # TODO: 改用 logging 記錄異常
            print(e)
            return None

    def _to_learning(self, data: dict | None) -> None:
        """從休息狀態轉換到學習狀態時更新上下文次數與重置時間。

        Args:
            data (dict | None): 提供額外更新的資料配置。

        Returns:
            None
        """
        self.context["current_count"] += 1
        self.context["countdown"] = self.context["learning_t"] * 60

    def _to_rest(self, data: dict | None) -> None:
        """從學習狀態轉換到休息狀態，依照當前次數決定進行短休息或長休息。

        Args:
            data (dict | None): 提供額外更新的資料配置。

        Returns:
            None
        """
        if self.context["current_count"] % self.context["long_rest_interval"] == 0:
            self.context["countdown"] = self.context["long_rest_t"] * 60
        else:
            self.context["countdown"] = self.context["short_rest_t"] * 60


def add_history(context: dict, state: int, msg: str | None = None) -> None:
    """將目前的狀態轉換資訊增加至上下文歷史紀錄列表中。

    Args:
        context (dict): 番茄鐘上下文。
        state (int): 當前要記錄變更的目標狀態 Enum 值。
        msg (str | None): 可選的附加說明訊息。

    Returns:
        None
    """
    # TODO: 時間格式可以考慮儲存為 ISO 8601 或更容易閱讀的格式代碼 (如 timestamp)
    context["history"].append(
        {
            "time": time.time(),
            "state": str(PomodoroState.get_name(state)),
            "msg": msg,
        }
    )
