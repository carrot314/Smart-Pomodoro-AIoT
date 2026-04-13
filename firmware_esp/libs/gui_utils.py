import framebuf


class GUIUtils:
    @staticmethod
    def draw_icon(display, icon_data, x, y, width=16, height=16):
        """繪製位圖圖標"""
        fb = framebuf.FrameBuffer(icon_data, width, height, framebuf.MONO_HLSB)
        display.framebuf.blit(fb, x, y)

    @staticmethod
    def draw_status_bar(display, wifi_connected, ws_connected, time_str="00:00"):
        """
        繪製頂部狀態欄 (0-11px)
        :param wifi_connected: bool
        :param ws_connected: bool
        :param time_str: str "HH:MM"
        """
        # 繪製底線
        display.framebuf.hline(0, 11, 128, 1)

        # Wi-Fi 狀態 (最左側)
        w_char = "w" if wifi_connected else "x"
        display.text(w_char, 2, 2, 1)

        # WebSocket 狀態 (最右側，x=118 留出空間)
        s_char = "s" if ws_connected else "x"
        display.text(s_char, 118, 2, 1)

        # 時間 (居中)
        display.text(time_str, 44, 2, 1)
