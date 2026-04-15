# gui_utils.py
# NOTE: 此模組保留作向下相容使用，新程式請改用 DisplayManager。
# FUTURE: 待所有 App 遷移至 DisplayManager 後可移除此模組。
from display_manager import DisplayManager


class GUIUtils:
    """舊版 GUI 工具靜態類別（已棄用）

    此類別的方法現已轉為對 DisplayManager 的薄薄封裝。
    """

    @staticmethod
    def draw_icon(display, icon_data, x, y, width=16, height=16):
        """繪製位圖圖標（相容舊介面）"""
        dm = DisplayManager(display)
        dm.draw_icon(icon_data, x, y, width, height)

    @staticmethod
    def draw_status_bar(display, wifi_connected, ws_connected, time_str="00:00"):
        """繪製頂部狀態欄（相容舊介面）"""
        dm = DisplayManager(display)
        dm.draw_status_bar(wifi_connected, ws_connected, time_str)
