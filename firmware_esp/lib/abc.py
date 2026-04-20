# abc.py - 給 ESP32 的假模組


class ABC:
    """假的 ABC 類別，只為了讓繼承語法不報錯"""

    pass


def abstractmethod(func):
    """假的裝飾器，直接回傳原函式，不做任何檢查"""
    return func
