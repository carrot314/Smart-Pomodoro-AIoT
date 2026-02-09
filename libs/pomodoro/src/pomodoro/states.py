"""states.py 定義番茄鐘的各種狀態常數與名稱映射。"""

# 嘗試匯入 MicroPython 的 const，如果是在標準 Python 跑則定義一個偽函數

try:
    from micropython import const  # pyright: ignore[reportMissingImports]
except ImportError:

    def const(val: int) -> int:
        return val


class PomodoroState:
    """番茄鐘狀態枚舉與輔助方法。

    定義了番茄鐘運作過程中的各種狀態，並提供狀態 ID 與名稱之間的轉換。
    """

    WORK = const(0)
    SHORT_BREAK = const(1)
    LONG_BREAK = const(2)
    PAUSE = const(3)
    STOP = const(4)

    # 狀態名稱映射
    _STATE_NAMES = {
        WORK: "WORK",
        SHORT_BREAK: "SHORT_BREAK",
        LONG_BREAK: "LONG_BREAK",
        PAUSE: "PAUSE",
        STOP: "STOP",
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
