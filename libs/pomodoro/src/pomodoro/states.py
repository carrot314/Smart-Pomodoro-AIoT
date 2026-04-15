"""states.py 定義番茄鐘的各種狀態常數與名稱映射"""

# 嘗試匯入 MicroPython 的 const，如果是在標準 Python 跑則定義一個偽函數

try:
    from micropython import const  # pyright: ignore[reportMissingImports]
except ImportError:

    def const(val: int) -> int:
        """MicroPython const 的替代實作

        Args:
            val (int): 原始值

        Returns:
            int: 傳回原始值
        """
        return val


class PomodoroState:
    """番茄鐘狀態枚舉與輔助方法

    定義了番茄鐘運作過程中的各種狀態，並提供狀態 ID 與名稱之間的轉換
    """

    # 基本狀態: 待機/運行/暫停
    IDLE = const(0)
    PAUSE = const(1)
    WORK = const(2)

    # 運行次級狀態: 學習/短休息/長休息
    LEARNING = const(21)
    REST = const(22)
    LONG_REST = const(221)
    SHORT_REST = const(222)

    # 狀態名稱映射
    _STATE_NAMES = {
        IDLE: "IDLE",
        PAUSE: "PAUSE",
        WORK: "WORK",
        LEARNING: "LEARNING",
        REST: "REST",
        LONG_REST: "LONG_REST",
        SHORT_REST: "SHORT_REST",
    }
    ALL_STATES = tuple(_STATE_NAMES.values())

    @classmethod
    def get_name(cls, state_id: int) -> str:
        """取得狀態名稱

        Args:
            state_id (int): 狀態ID

        Returns:
            str: 狀態名稱
        """
        return cls._STATE_NAMES.get(state_id, f"UNKNOWN_STATE({state_id})")


class PomodoroSignal:
    """番茄鐘信號枚舉與輔助方法

    定義了番茄鐘運作過程中的各種信號，並提供信號 ID 與名稱之間的轉換
    """

    STOP = const(0)  # 停止當前活動
    INTERRUPT = const(1)  # 中斷當前活動
    START = const(2)  # 開始計時
    NEXT = const(3)  # 下一個活動

    # 訊號名稱映射
    _SIGNAL_NAMES = {
        STOP: "STOP",
        INTERRUPT: "INTERRUPT",
        START: "START",
        NEXT: "NEXT",
    }
    ALL_SIGNALS = tuple(_SIGNAL_NAMES.values())

    @classmethod
    def get_name(cls, signal_id: int) -> str:
        """取得訊號名稱

        Args:
            signal_id (int): 訊號ID

        Returns:
            str: 訊號名稱
        """
        return cls._SIGNAL_NAMES.get(signal_id, f"UNKNOWN_SIGNAL({signal_id})")
