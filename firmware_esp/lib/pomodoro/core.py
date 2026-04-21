"""core.py 存放狀態機邏輯

本模組內含負責處理番茄鐘各個階段的核心狀態機，
包含主狀態機 (PomodoroTimer) 和次級狀態機 (_SessionStateMachine)。
透過時間戳與同步 update 機制，實現了雙層決策機制的狀態切換。
"""

try:
    from typing import Any
except ImportError:
    pass
import time

from .states import PomodoroSignal, PomodoroState


def get_precise_time() -> float:
    """獲取高精度的浮點數秒 (兼容 CPython 與 MicroPython)"""

    # 針對 MicroPython 版本
    # if hasattr(time, "ticks_ms"):
    #     return time.time() + (time.ticks_ms() % 1000) / 1000.0

    # CPython 的 time.time() 本身就是浮點數
    return time.time()


# 初始番茄鐘的上下文屬性定義
# 上下文 (Context) 用於在狀態流轉時保持資料的共享與持續性
INIT_CONTEXT: dict[str, Any] = {
    # "start_time": None,  # 記錄番茄鐘開始運行的 Unix 時間戳
    "target_count": 4,  # 目標番茄鐘循環次數 (達標後會自動停止)
    "current_count": 1,  # 目前正在進行的循環次數 (從 1 開始)
    "learning_t": 25,  # 每次專注學習的時長 (單位: 分鐘)
    "short_rest_t": 5,  # 每次短休息的時長 (單位: 分鐘)
    "long_rest_t": 15,  # 每次長休息的時長 (單位: 分鐘)
    "long_rest_interval": 4,  # 每經歷幾次學習後進入長休息 (預設為 4 次)
    # "countdown": 0,  # 當前狀態下的剩餘倒數計時 (單位: 秒)
    # "history": None,  # 用來追蹤狀態轉換的歷史紀錄列表
    # "trigger_time": 0,  # 預計轉換到下一個階段的時間戳
    "rest_type": None,  # 當前休息類型 (LONG_REST 或 SHORT_REST)
}


# 主狀態機
class PomodoroTimer:
    """番茄鐘主狀態機

    負責處理最上層的任務生命週期，如工作 (WORK)、暫停 (PAUSE)、待機 (IDLE) 等大狀態控制，
    外部可透過 update 函式推進時間，或注入驅動訊號以觸發狀態轉換。
    """

    def __init__(
        self, init_state: int | None = None, context: dict | None = None
    ) -> None:
        """初始化主狀態機。

        建構時綁定狀態機的初始狀態、轉換規則以及上下文資料。

        Args:
            init_state (int | None): 初始狀態，如果未提供則預設為 PomodoroState.IDLE (待機)。
            context (dict | None): 初始上下文儲存資料，若未提供則複製 INIT_CONTEXT 作為預設值。

        Returns:
            None
        """
        # 如果沒有指定，預設狀態就是 IDLE (待機)
        self.state = PomodoroState.IDLE if init_state is None else init_state

        # rules 定義了狀態轉換表 (Transitions)
        # 字典結構: { 目前狀態: { 觸發訊號: (目標狀態, 觸發時執行的回呼函數) } }
        self.rules = {
            PomodoroState.IDLE: {
                PomodoroSignal.START: (PomodoroState.WORK, self._on_start),
                # PomodoroSignal.STOP: (PomodoroState.IDLE,), # 結束運行的處理可後續擴充
            },
            PomodoroState.WORK: {
                PomodoroSignal.STOP: (PomodoroState.IDLE, self._to_idle),
                PomodoroSignal.INTERRUPT: (PomodoroState.PAUSE, self._to_pause),
            },
            PomodoroState.PAUSE: {
                PomodoroSignal.START: (PomodoroState.WORK, self._on_start),
                PomodoroSignal.STOP: (PomodoroState.IDLE, self._to_idle),
            },
        }

        # 設置上下文資料，若未提供則拷貝 INIT_CONTEXT 並初始化
        if context is not None:
            self.context = context.copy()
        else:
            self.context = INIT_CONTEXT.copy()
        # 初始化並綁定次級狀態機，接手 WORK 狀態內的邏輯
        self.session = _SessionStateMachine(context=self.context)

    def start(self, data: dict | None = None) -> None:
        """啟動主狀態機的狀態機。

        這是狀態機的心臟，啟動後會:
        1. 首先從當前狀態利用 START 訊號進入運行狀態。
        2. 計算首次學習/工作應結束的 target 觸發時間 (`trigger_time`)。
        3. 之後依賴外部定期調用 `update`，當到達時間便自動送出 NEXT 事件進行切換。
        4. 當執行次數達到 `target_count` 時自動結束回到 IDLE。

        Args:
            data (dict | None): 啟動時附帶的初始組態或更新資料。

        Returns:
            None
        """
        # NOTE: 只有在非 WORK 狀態時（如 IDLE 首次啟動），才需要觸發 START 訊號初始化 session；
        # 若已在 WORK 狀態則不重複初始化，避免覆蓋倒計時資料。
        if self.state != PomodoroState.WORK:
            ts = get_precise_time()
            self._transition(PomodoroSignal.START, data, timestamp=ts)

    def update(
        self,
        signal: int | None = None,
        data: dict | None = None,
        msg: str | None = None,
        timestamp: float | None = None,
    ) -> None:
        """推進主狀態機狀態的核心函式。

        外部迴圈或計時器應定時呼叫此方法。
        當傳入 `signal` 即視為外部即時事件進行強制轉換（如用戶按了暫停）。
        若無 `signal`，則會透過傳入（或產生）的 `timestamp`，檢查是否抵達 `trigger_time`，
        時間到了便發送 NEXT 推進下一個子狀態。

        Args:
            signal (int | None): 外部觸發的特別訊號 (例: 中斷 / 恢復)。
            data (dict | None): 準備餵給轉換 action 的參數資料。
            msg (str | None): 可選的使用者自定義訊息，用於紀錄軌跡。
            timestamp (float | None): 當前的 Unix 時間戳。如果未提供，將自動採用系統當前時間。
        """
        timestamp = get_precise_time() if timestamp is None else timestamp
        if signal is not None:
            # 若收到的是 NEXT 訊號，直接轉交次級狀態機處理並更新觸發時間
            if signal == PomodoroSignal.NEXT:
                self.session._transition(PomodoroSignal.NEXT, data, timestamp=timestamp)
                self.context["trigger_time"] = timestamp + self.context.get(
                    "countdown", 0
                )
            else:
                # 其餘訊號（如 INTERRUPT、STOP）交由主狀態機處理
                self._transition(signal, data, msg, timestamp)
        elif (
            timestamp >= self.context.get("trigger_time", 0)
            and self.state == PomodoroState.WORK
        ):
            # 已到達觸發時間：告知次級狀態機進行「學習 <-> 休息」切換
            # 若當前正在學習且已是最後一個目標次數，則直接結束整個番茄鐘
            if (
                self.session.state == PomodoroState.LEARNING
                and self.context["current_count"] == self.context["target_count"]
            ):
                self._transition(PomodoroSignal.STOP, timestamp=timestamp)
                return
            self.session._transition(PomodoroSignal.NEXT, data, timestamp=timestamp)
            # 更新下一階段的觸發時間
            self.context["trigger_time"] = timestamp + self.context.get("countdown", 0)

    def _get_effective_state(self) -> int:
        """獲取當前的絕對有效狀態。

        若主狀態為 WORK，則返回次級狀態機的細部狀態（如 LEARNING、REST）；
        否則直接返回主狀態。

        Returns:
            int: 當前有效的狀態整數值 (PomodoroState 列舉對應值)。
        """
        if self.state == PomodoroState.WORK:
            return self.session.state
        return self.state

    def _transition(
        self,
        signal: int,
        data: dict | None = None,
        msg: str | None = None,
        timestamp: float | None = None,
    ) -> None:
        """執行主狀態機的狀態轉換與歷史紀錄寫入。

        從 self.rules 中查找對應的轉換目標並執行定義的 callback，如果轉換成功則會新增一筆歷史紀錄。

        Args:
            signal (int): 觸發轉換的訊號 (PomodoroSignal 列舉值)。
            data (dict | None): 傳遞給轉換回呼動作的資料參數。
            msg (str | None): 與本次轉換相關聯的附加說明文字，會一併寫入歷史紀錄。
            timestamp (float | None): 當前的 Unix 時間戳，用於歷史紀錄的時間標記。

        Returns:
            None

        Raises:
            ValueError: 如果目前狀態下不支援傳入的訊號轉換 (當 signal 不在目前的 rules 字典內)。
        """
        try:
            # 取得下一個目標狀態與應執行的動作
            state, action = self.rules[self.state][signal]
        except KeyError:
            # FUTURE: 考慮列印詳細日誌並使用自定義例外類別，以便前端或呼叫端做更細緻的錯誤處理
            raise ValueError(f"[錯誤] 目前狀態 '{self.state}' 不支援訊號 '{signal}'")

        try:
            # 轉換前：先取得目前的「絕對狀態」
            old_state = self._get_effective_state()
            action(
                data=data, timestamp=timestamp
            )  # 執行對應的鉤子函數 (例如 _on_start, _to_idle 等)
            self.state = state
            new_state = self._get_effective_state()
            # 只有當絕對狀態真的改變時，才寫入 history (例如 [0, 21] 或 [21, 1])
            if old_state != new_state:
                add_history(self.context, old_state, new_state, msg, timestamp)
        except Exception as e:
            # FUTURE: 改用 logging.error(e, exc_info=True) 處理異常日誌
            print(e)

    def _on_start(
        self, data: dict | None = None, timestamp: float | None = None
    ) -> None:
        """內部呼叫用以處理 START 訊號時更新狀態。

        負責準備番茄鐘的運行環境，包括重置開始時間及設定初始的倒數時間。
        兩種情境會進入此函數：
        - 當前狀態是 IDLE：表示用戶希望開始一個新的番茄鐘，進行完整資料初始化。
        - 當前狀態是 PAUSE：表示用戶希望從暫停中恢復，進行倒計時補正。

        Args:
            data (dict | None): 外部傳入可更新配置用的字典參數。
            timestamp (float | None): 當前的 Unix 時間戳。如果未提供，將自動採用系統當前時間。

        Returns:
            None
        """
        timestamp = get_precise_time() if timestamp is None else timestamp
        if self.state == PomodoroState.PAUSE:
            # 從暫停恢復：依照剩餘倒計時重新計算觸發時間
            if self.context.get("trigger_time", None) is not None:
                self.context["trigger_time"] = timestamp + self.context.get(
                    "countdown", 0
                )
            return
        else:
            # 從 IDLE 首次啟動：初始化完整的工作階段資料
            self.context["start_time"] = timestamp
            self.context["history"] = []
            self.context["countdown"] = self.context["learning_t"] * 60
            self.context["trigger_time"] = timestamp + self.context["countdown"]
            self.context["current_count"] = 1

    def _to_pause(
        self, data: dict | None = None, timestamp: float | None = None
    ) -> None:
        """內部呼叫用以處理 INTERRUPT (暫停) 訊號。

        記錄暫停時剩餘的倒計時秒數，以便恢復時能正確補正 trigger_time。

        Args:
            data (dict | None): 外部傳入可更新配置用的字典參數。
            timestamp (float | None): 當前的 Unix 時間戳。如果未提供，將自動採用系統當前時間。

        Returns:
            None
        """
        # FUTURE: 預留後續如儲存中斷時間點的擴充點
        timestamp = get_precise_time() if timestamp is None else timestamp
        if self.context.get("trigger_time", None) is not None:
            self.context["countdown"] = max(0, self.context["trigger_time"] - timestamp)

    def _to_idle(
        self, data: dict | None = None, timestamp: float | None = None
    ) -> None:
        """內部呼叫處理 STOP (停止/返回待機) 訊號。

        當前版本停止時不需特殊重置操作，由下一次 `start()` 呼叫負責初始化。

        Args:
            data (dict | None): 外部傳入可更新配置用的字典參數。
            timestamp (float | None): 當前的 Unix 時間戳。

        Returns:
            None
        """
        # FUTURE: 若需要在停止時持久化歷史資料或清空 context，可在此實作
        pass

    def now(self) -> dict:
        """回傳當前狀態的完整資訊快照。

        將內部狀態與上下文打包，方便外部 UI 或 API 查詢目前番茄鐘狀態。

        Returns:
            dict: 包含以下鍵值的狀態字典：
                - 所有 context 內的欄位（target_count、current_count、countdown 等）
                - state (int): 主狀態機當前狀態
                - sub_state (int | None): 次級狀態（僅在 WORK 時有值，否則為 None）
                - countdown (float): 剩餘倒計時秒數（WORK 狀態下即時計算）
        """
        state_dict = dict(self.context)
        state_dict["history"] = list(self.context["history"])
        if self.state == PomodoroState.WORK and "trigger_time" in state_dict:
            # 即時計算當前剩餘倒計時，防止出現負數
            state_dict["countdown"] = max(
                0, state_dict["trigger_time"] - get_precise_time()
            )
        state_dict["state"] = self.state
        state_dict["sub_state"] = (
            self.session.state if self.state == PomodoroState.WORK else None
        )
        return state_dict


# 次級狀態機
class _SessionStateMachine:
    """次級狀態機

    負責處理番茄鐘工作 (WORK) 期間內部的細部狀態輪轉機制。
    它掌管著「學習中 (LEARNING)」與「休息中 (REST)」之間的反覆切換，並負責計算何時應該執行長休息。
    """

    def __init__(
        self, init_state: int | None = None, context: dict | None = None
    ) -> None:
        """初始化次級狀態機。

        Args:
            init_state (int | None): 初始狀態，如果未提供則預設為 PomodoroState.LEARNING (學習中)。
            context (dict | None): 本次番茄鐘任務共享的上下文儲存資料字典。

        Returns:
            None
        """
        # 預設次級狀態機起手為學習狀態
        self.state = PomodoroState.LEARNING if init_state is None else init_state

        # 定義次級狀態的轉換規則
        self.rules = {
            PomodoroState.LEARNING: {
                PomodoroSignal.NEXT: (PomodoroState.REST, self._to_rest),
            },
            PomodoroState.REST: {
                PomodoroSignal.NEXT: (PomodoroState.LEARNING, self._to_learning),
            },
        }

        # 共享主狀態機的 context 以便更新次數與倒計時
        if context is not None:
            self.context = context
        else:
            self.context = INIT_CONTEXT.copy()
        self.context.setdefault("history", [])

    def _transition(
        self,
        signal: int,
        data: dict | None = None,
        msg: str | None = None,
        timestamp: float | None = None,
    ) -> str | None:
        """執行次級狀態機的狀態轉換邏輯。

        會接手主動呼叫 `_to_rest` 或 `_to_learning` 以精確計算剩餘秒數，並做歷史紀錄存放。

        Args:
            signal (int): 觸發轉換的目標訊號 (例如倒數結束自動送出的 PomodoroSignal.NEXT)。
            data (dict | None): 傳遞給轉換過程的資料。
            msg (str | None): 可選的附加說明文字，會一併寫入歷史紀錄。
            timestamp (float | None): 當前的 Unix 時間戳，用於歷史紀錄的時間標記。

        Returns:
            str | None: 成功轉換後該狀態名稱的字串呈現，若發生異常則返回 None。

        Raises:
            ValueError: 在不可轉換的狀態嘗試傳入預期外訊號時拋出錯誤。
        """
        try:
            state, action = self.rules[self.state][signal]
        except KeyError:
            # FUTURE: 考慮列印詳細日誌並使用自定義例外類別，以便上層捕捉處理
            raise ValueError(f"[錯誤] 目前狀態 '{self.state}' 不支援訊號 '{signal}'")
        try:
            old_state = self.state
            action(data)  # 觸發具體的倒數設定和計數累加
            self.state = state
            # 次級狀態轉換時 (主狀態必然為 WORK)，直接紀錄學習與休息的切換
            if old_state != self.state:
                add_history(self.context, old_state, self.state, msg, timestamp)
            return PomodoroState.get_name(self.state)
        except Exception as e:
            # FUTURE: 改用 logging.error(e, exc_info=True) 記錄異常
            print(e)
            return None

    def _to_learning(self, data: dict | None) -> None:
        """從休息狀態轉換到學習狀態時更新上下文次數與重置時間。

        這是進入下一個番茄鐘週期的關鍵方法。

        Args:
            data (dict | None): 提供額外更新的資料配置參數。

        Returns:
            None
        """
        # 當從休息切換回學習，代表又開始了新的一次番茄歷程，故次數 + 1
        self.context["current_count"] += 1
        # 重設倒計時秒數為學習時間
        self.context["countdown"] = self.context["learning_t"] * 60
        self.context["rest_type"] = None

    def _to_rest(self, data: dict | None) -> None:
        """從學習狀態轉換到休息狀態時的處理邏輯。

        負責依照當前進行的次數，動態判斷應該進入「短休息」還是「長休息」。

        Args:
            data (dict | None): 提供額外更新的資料配置。

        Returns:
            None
        """
        # FUTURE: 目前最後一輪還會進行休息，可考慮達到目標次數後直接結束而不進入休息
        # 利用取餘數判斷是否已達長休息間隔條件
        if self.context["current_count"] % self.context["long_rest_interval"] == 0:
            self.context["countdown"] = self.context["long_rest_t"] * 60
            self.context["rest_type"] = PomodoroState.LONG_REST
        else:
            self.context["countdown"] = self.context["short_rest_t"] * 60
            self.context["rest_type"] = PomodoroState.SHORT_REST


def add_history(
    context: dict,
    from_state: int,
    to_state: int,
    msg: str | None = None,
    timestamp: float | None = None,
) -> None:
    """將目前的狀態轉換資訊增加至上下文歷史紀錄列表中。

    這為系統提供了完整的狀態變動審計軌跡，有助於後面的 UI 渲染或資料分析。

    Args:
        context (dict): 綁定的番茄鐘上下文儲存庫。
        from_state (int): 轉換前的來源狀態 Enum 對應整數。
        to_state (int): 轉換後的目標狀態 Enum 對應整數。
        msg (str | None): 可選的附加說明文字資訊。
        timestamp (float | None): 當前的 Unix 時間戳。如果未提供，將自動採用系統當前時間。

    Returns:
        None
    """
    timestamp = get_precise_time() if timestamp is None else timestamp
    context["history"].append(
        {
            "time": timestamp,
            "change": (from_state, to_state),
            "msg": msg,
        }
    )
