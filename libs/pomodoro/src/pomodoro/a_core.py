"""core.py 存放狀態機邏輯

本模組內含負責處理番茄鐘各個階段的核心狀態機，
包含主狀態機 (APomodoroTimer) 和次級狀態機 (_ASessionStateMachine)。
透過非同步事件佇列與倒數計時迴圈，實現了雙層決策機制的狀態切換。
"""

try:
    import asyncio
except ImportError:
    import uasyncio as asyncio  # pyright: ignore[reportMissingImports]
import time

from .states import PomodoroSignal, PomodoroState

# 初始番茄鐘的上下文屬性定義
# 上下文 (Context) 用於在狀態流轉時保持資料的共享與持續性
INIT_CONTEXT = {
    "start_time": None,  # 記錄番茄鐘開始運行的 Unix 時間戳
    "target_count": 4,  # 目標番茄鐘循環次數 (達標後會自動停止)
    "current_count": 1,  # 目前正在進行的循環次數 (從 1 開始)
    "learning_t": 25,  # 每次專注學習的時長 (單位: 分鐘)
    "short_rest_t": 5,  # 每次短休息的時長 (單位: 分鐘)
    "long_rest_t": 15,  # 每次長休息的時長 (單位: 分鐘)
    "long_rest_interval": 4,  # 每經歷幾次學習後進入長休息 (預設為 4 次)
    "countdown": 0,  # 當前狀態下的剩餘倒數計時 (單位: 秒)
    "history": None,  # 用來追蹤狀態轉換的歷史紀錄列表
}


try:
    # 嘗試使用 CPython 完整的 asyncio.Queue
    _Queue = asyncio.Queue  # pyright: ignore[reportAssignmentType]
    _QueueEmptyError = asyncio.QueueEmpty  # pyright: ignore[reportAssignmentType]
except AttributeError:
    # MicroPython 環境：使用輕量替代實作
    class _QueueEmptyError(Exception):  # pyright: ignore[reportGeneralTypeIssues]
        pass

    class _Queue:  # pyright: ignore[reportGeneralTypeIssues]
        def __init__(self):
            self._data = []

        async def put(self, item):
            self._data.append(item)

        def get_nowait(self):
            if not self._data:
                raise _QueueEmptyError()
            return self._data.pop(0)


# 主狀態機
class APomodoroTimer:
    """番茄鐘主狀態機

    負責處理最上層的任務生命週期，如工作 (WORK)、暫停 (PAUSE)、待機 (IDLE) 等大狀態控制，
    並接收外部非同步事件的驅動訊號以觸發狀態轉換。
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

        # 設置上下文資料，若未提供則深拷貝 INIT_CONTEXT 並初始化開始時間
        if context is not None:
            self.context = context
        else:
            self.context = INIT_CONTEXT.copy()
            if self.context["start_time"] is None:
                self.context["start_time"] = time.time()
            if self.context["history"] is None:
                self.context["history"] = []

        # 建立非同步佇列，作為外部事件傳遞進狀態機的通道
        self.event_queue = _Queue()

    # TODO: 模板,待修改 (此處為統一對外的訊息發送接口)
    async def send_event(self, event: int, msg: str | None = None) -> None:
        """提供外部將事件推送至主狀態機的接口。

        非同步地將事件訊號壓入佇列中，以便主狀態機輪詢時讀取處理。

        Args:
            event (int): 觸發狀態轉換的訊號 (PomodoroSignal 列舉值)。
            msg (str | None): 與事件相關聯的額外文字訊息，便於日誌與追蹤。

        Returns:
            None
        """
        await self.event_queue.put((event, msg))
        # FUTURE: 為了提升正式環境的可維護性，建議使用標準庫 logging 模組
        # 替代 print，以便統一管理日誌輸出
        print(f"[事件發送] 已將事件 '{event}' 送入狀態機")

    async def start(self, data: dict | None = None) -> None:
        """啟動主狀態機的非同步輪詢迴圈。

        這是狀態機的心臟，啟動後會:
        1. 首先從當前狀態利用 START 訊號進入運行狀態。
        2. 接著進入 `while` 迴圈持續監聽並提取 event_queue。
        3. 若無外部事件，則每秒執行一次倒數計時 (`countdown`)。
        4. 當倒數結束，自動送出 NEXT 事件給次級狀態機進行 "學習/休息" 的切換。
        5. 當執行次數達到 `target_count` 時自動結束。

        Args:
            data (dict | None): 啟動時附帶的初始組態或更新資料。

        Returns:
            None
        """
        # [修改 1]：只有在剛啟動 (IDLE) 時，才需要手動觸發進入 WORK 並初始化 session
        if self.state == PomodoroState.IDLE:
            # 手動觸發從 IDLE 轉換為 WORK 狀態
            self._transition(PomodoroSignal.START, data)
            # 初始化並綁定次級狀態機，接手 WORK 狀態內的邏輯
            self.session = _ASessionStateMachine(context=self.context)

        # 當主狀態機處於非 IDLE，且目標次數未滿時持續執行
        while (
            self.state != PomodoroState.IDLE
            and self.context["current_count"] <= self.context["target_count"]
        ):
            # FUTURE: 似乎可以使用 asyncio.wait_for(..., timeout=1) 替代 get_nowait() 和 sleep(1)
            # 的輪詢模式，能進一步避免可能的延遲並提升響應時間
            try:
                # 嘗試拿取佇列中的外部事件
                signal, msg = self.event_queue.get_nowait()
                # --- 有收到事件的處理邏輯 ---
                # 將訊號導向狀態轉移函數
                self._transition(signal, data, msg)
            except _QueueEmptyError:
                # 沒有收到事件，則被動進入 1 秒的等待，模擬倒計時流逝
                # FUTURE: 改成取當前時間與結束時間的差值，系統時間偏移，
                # 產生實際時間超過排程時間的問題
                if self.state != PomodoroState.PAUSE:
                    await asyncio.sleep(1)
                    self.context["countdown"] -= 1

                # 如果計時器歸零
                if self.context["countdown"] <= 0:
                    # 告知次級狀態機進行 "學習 <-> 休息" 切換
                    self.session.transition(PomodoroSignal.NEXT, data)

                    # 判斷是否已經達成使用者設定的目標次數，若達成則傳送停止訊號中止循環
                    if self.context["current_count"] > self.context["target_count"]:
                        self._transition(PomodoroSignal.STOP)

    def _transition(
        self, signal: int, data: dict | None = None, msg: str | None = None
    ) -> None:
        """執行主狀態機的狀態轉換與歷史紀錄寫入。

        從 self.rules 中查找對應的轉換目標並執行定義的 callback，如果轉換成功則會新增一筆歷史紀錄。

        Args:
            signal (int): 觸發轉換的訊號 (PomodoroSignal 列舉值)。
            data (dict | None): 傳遞給轉換回呼動作的資料參數。
            msg (str | None): 與本次轉換相關聯的附加說明文字，會一併寫入歷史紀錄。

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
            old_state = self.state
            action(data)  # 執行對應的鉤子函數 (例如 _on_start, _to_idle 等)
            add_history(self.context, old_state, state, msg)  # 紀錄軌跡
            self.state = state
        except Exception as e:
            # FUTURE: 改用 logging.error(e, exc_info=True) 處理異常日誌
            print(e)

    def _on_start(self, data: dict | None = None) -> None:
        """內部呼叫用以處理 START 訊號時更新狀態。

        負責準備番茄鐘的運行環境，包括重置開始時間及設定初始的倒數時間。

        Args:
            data (dict | None): 外部傳入可更新配置用的字典參數。

        Returns:
            None
        """
        if self.context["history"]:
            # TODO: 處理 "再啓動" (從暫停恢復) 的具體邏輯細節
            return

        # 若有新資料則覆蓋更新當前上下文
        if data is not None:
            self.context.update(data)

        # 設定番茄鐘開始的時間戳
        self.context["start_time"] = time.time()
        # 更新初始倒計時為設定的學習時間 (轉換為秒)
        self.context["countdown"] = int(self.context["learning_t"] * 60)

    def _to_pause(self, data: dict | None = None) -> None:
        """內部呼叫用以處理 INTERRUPT (暫停) 訊號。

        Args:
            data (dict | None): 外部傳入可更新配置用的字典參數。

        Returns:
            None
        """
        # FUTURE: 當前暫停部分無需特殊操作，因為 while 迴圈會在狀態變更為 PAUSE 時
        # 結束倒數，預留後續如儲存中斷時間的擴充點
        pass

    def _to_idle(self, data: dict | None = None) -> None:
        """內部呼叫處理 STOP (停止/返回待機) 訊號。

        負責重置內部的倒數計時以便下一次的啟動。

        Args:
            data (dict | None): 外部傳入可更新配置用的字典參數。

        Returns:
            None
        """
        # XXX: 正常完成番茄鐘時也會經過這裏,直接重置會導致無法得到正確資訊

        # self.context["countdown"] = int(self.context["learning_t"] * 60)
        # self.context["history"] = []
        # self.context["current_count"] = 1
        pass

    def now(self) -> dict:
        """回傳當前狀態的完整資訊。

        將內部狀態與上下文打包，方便外部 UI 或 API 查詢目前番茄鐘快照。

        Returns:
            dict: 包含當前所有上下文與字母表示的 state 狀態的字典。
        """
        state_dict = self.context.copy()
        # 1. 取得主狀態 (例如: WORK, IDLE, PAUSE)
        state_dict["state"] = PomodoroState.get_name(self.state)
        # 2. 如果正在 WORK 狀態，且 session 已經建立，就把次級狀態也加進去
        if self.state == PomodoroState.WORK and hasattr(self, "session"):
            state_dict["sub_state"] = PomodoroState.get_name(self.session.state)
        else:
            # 如果不在 WORK (比如暫停或待機)，就沒有次級狀態
            state_dict["sub_state"] = None
        return state_dict


# 次級狀態機
class _ASessionStateMachine:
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
            if self.context["start_time"] is None:
                self.context["start_time"] = time.time()
            if self.context["history"] is None:
                self.context["history"] = []

        # 同樣設立佇列接收事件 (提供更細緻控制的可能性)
        self.event_queue = _Queue()

    # TODO: 模板,待修改 (同主狀態機，為後續擴充預留的事件入口)
    async def send_event(self, event_name: str, data: dict | None = None) -> None:
        """供外部傳送事件至次級狀態機以觸發轉換的接口。

        Args:
            event_name (str): 觸發事件的名稱。
            data (dict | None): 與事件關聯的字典資料。

        Returns:
            None
        """
        await self.event_queue.put({"name": event_name, "data": data})
        # FUTURE: 可考慮替換為標準庫 logging 模組
        print(f"[事件發送] 已將事件 '{event_name}' 送入狀態機")

    def transition(
        self, signal: int, data: dict | None = None, msg: str | None = None
    ) -> str | None:
        """執行次級狀態機的狀態轉換邏輯。

        會接手主動呼叫 `_to_rest` 或 `_to_learning` 以精確計算剩餘秒數，並做歷史紀錄存放。

        Args:
            signal (int): 觸發轉換的目標訊號 (例如倒數結束自動送出的 PomodoroSignal.NEXT)。
            data (dict | None): 傳遞給轉換過程的資料。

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
            add_history(self.context, old_state, self.state, msg)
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

    def _to_rest(self, data: dict | None) -> None:
        """從學習狀態轉換到休息狀態時的處理邏輯。

        負責依照當前進行的次數，動態判斷應該進入「短休息」還是「長休息」。

        Args:
            data (dict | None): 提供額外更新的資料配置。

        Returns:
            None
        """
        # 利用取餘數判斷是否已達長休息間隔條件
        if self.context["current_count"] % self.context["long_rest_interval"] == 0:
            self.context["countdown"] = self.context["long_rest_t"] * 60
        else:
            self.context["countdown"] = self.context["short_rest_t"] * 60


def add_history(
    context: dict, from_state: int, to_state: int, msg: str | None = None
) -> None:
    """將目前的狀態轉換資訊增加至上下文歷史紀錄列表中。

    這為系統提供了完整的狀態變動審計軌跡，有助於後面的 UI 渲染或資料分析。

    Args:
        context (dict): 綁定的番茄鐘上下文儲存庫。
        from_state (int): 轉換前的來源狀態 Enum 對應整數。
        to_state (int): 轉換後的目標狀態 Enum 對應整數。
        msg (str | None): 可選的附加說明文字資訊。

    Returns:
        None
    """
    context["history"].append(
        {
            "time": time.time(),
            "change": (from_state, to_state),
            "msg": msg,
        }
    )