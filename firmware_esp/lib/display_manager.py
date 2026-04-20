# display_manager.py - 0.96吋雙色 OLED 顯示管理器
#
# 硬體規格說明：
#   - 解析度: 128 x 64 像素
#   - 雙色分區 (硬體固定，無法更改):
#       * 黃色區域 (YELLOW_ZONE): row 0  ~ row 15  (共 16 行)
#       * 藍色區域 (BLUE_ZONE)  : row 16 ~ row 63  (共 48 行)
#   - 驅動晶片: SSD1306 (I2C), 與單色版完全相容
#
# 設計原則：
#   - 黃色區頂欄 (0-15)  → 標題/狀態/App 名稱  (高對比度、顯眼易讀)
#   - 藍色區內容 (16-63) → 主要資訊內容
#   - 提供統一的 draw_header() 與縮放文字工具，子類不需重覆實作

import time

import framebuf

# ─────────────────────────────────────────────
#  連線狀態像素圖標 (8×8 px, MONO_HLSB 格式)
#  Bit 7 (MSB) = 最左像素, Bit 0 (LSB) = 最右像素
# ─────────────────────────────────────────────

# Wi-Fi 已連接：同心弧形 + 底部圓點（經典 Wi-Fi 圖示）
#  Row: .######.  → 外弧頂部
#       #......#  → 外弧兩側
#       ..####..  → 中弧頂部
#       .#....#.  → 中弧兩側
#       ...##...  → 內弧
#       ........
#       ...##...  → 圓點
#       ........
_WIFI_ON = bytearray([
    0x7E, 0x81, 0x3C, 0x42,
    0x18, 0x00, 0x18, 0x00,
])

# Wi-Fi 未連接：X 字形（斷線直覺符號）
#  Row: #......#
#       .#....#.
#       ..#..#..
#       ...##...
#       ...##...
#       ..#..#..
#       .#....#.
#       #......#
_WIFI_OFF = bytearray([
    0x81, 0x42, 0x24, 0x18,
    0x18, 0x24, 0x42, 0x81,
])

# WebSocket 已連接：插頭圖示（有電線 = 已接通）
#  Row: ..#..#..  → 兩根插腳
#       ..#..#..  → 兩根插腳
#       .######.  → 插頭頂部
#       .#....#.  → 插頭本體
#       .#....#.  → 插頭本體
#       .######.  → 插頭底部
#       ...##...  → 電線
#       ...##...  → 電線
_WS_ON = bytearray([
    0x24, 0x24, 0x7E, 0x42,
    0x42, 0x7E, 0x18, 0x18,
])

# WebSocket 未連接：插頭圖示（無電線 = 已拔除）
#  Row: ..#..#..  → 兩根插腳
#       ..#..#..  → 兩根插腳
#       .######.  → 插頭頂部
#       .#....#.  → 插頭本體
#       .#....#.  → 插頭本體
#       .######.  → 插頭底部
#       ........  → 無電線
#       ........  → 無電線
_WS_OFF = bytearray([
    0x24, 0x24, 0x7E, 0x42,
    0x42, 0x7E, 0x00, 0x00,
])

# ─────────────────────────────────────────────
#  WiFi 連接中動畫幀（逐層由下往上點亮，共 3 幀）
#  Layer 1（最底/最內）= 內弧 + 圓點
#  Layer 2（中）       = 中弧
#  Layer 3（最頂/最外）= 外弧
# ─────────────────────────────────────────────

# 動畫幀 0：只有 Layer 1（內弧 + 圓點）
#  ...##...  → 內弧
#  ........
#  ...##...  → 圓點
_WIFI_ANIM_0 = bytearray([
    0x00, 0x00, 0x00, 0x00,
    0x18, 0x00, 0x18, 0x00,
])

# 動畫幀 1：Layer 1 + 2（內弧 + 中弧 + 圓點）
#  ..####..  → 中弧頂
#  .#....#.  → 中弧側
#  ...##...  → 內弧
#  ........
#  ...##...  → 圓點
_WIFI_ANIM_1 = bytearray([
    0x00, 0x00, 0x3C, 0x42,
    0x18, 0x00, 0x18, 0x00,
])

# 動畫幀 2：全亮（= _WIFI_ON，Layer 1+2+3 全亮）
# 直接使用 _WIFI_ON 常數，不重複定義

# WebSocket 連接中：整個插頭圖示閃爍用的空白幀
_WS_BLANK = bytearray(8)

# ─────────────────────────────────────────────
#  螢幕物理分區常數
# ─────────────────────────────────────────────
SCREEN_W = const(128)
SCREEN_H = const(64)

# 黃色頂欄 (row 0 ~ 15)
YELLOW_Y_START = const(0)
YELLOW_Y_END   = const(15)   # inclusive
YELLOW_H       = const(16)

# 藍色主內容區 (row 16 ~ 63)
BLUE_Y_START = const(16)
BLUE_Y_END   = const(63)     # inclusive
BLUE_H       = const(48)

# 頂欄底部分隔線 y 座標 (緊接黃色區底部)
HEADER_LINE_Y = const(15)

# 藍色區內部行距工具 (8px 字型，從 BLUE_Y_START 偏移)
# 藍色區共 48px, 可容納約 6 行 8px 文字
def blue_row(row_idx: int) -> int:
    """計算藍色區內第 N 行的 y 座標 (0-indexed, 行距 8px)

    Args:
        row_idx (int): 行索引，0 = 藍色區第一行 (y=16)

    Returns:
        int: 對應的螢幕 y 座標
    """
    return BLUE_Y_START + row_idx * 8


class DisplayManager:
    """0.96吋雙色 OLED 統一渲染工具集

    提供對雙色分區友好的繪圖方法，所有 App 的 on_loop()
    應優先使用此類的方法來保持視覺一致性。

    使用方式：
        dm = DisplayManager(manager.display)
        dm.clear()
        dm.draw_header("FOCUSING", "2/4")
        dm.draw_scaled_text("25:00", 4, 26, scale=3)
        dm.commit()
    """

    def __init__(self, display):
        """初始化 DisplayManager

        Args:
            display: SSD1306_I2C 實例，來自 AppManager.display
        """
        self._d = display

    # ─────────────────────────────────────────
    #  基礎操作
    # ─────────────────────────────────────────

    def clear(self) -> None:
        """清除整個螢幕 (填滿黑色)"""
        self._d.fill(0)

    def commit(self) -> None:
        """將 framebuffer 推送至 OLED 硬體顯示"""
        self._d.show()

    # ─────────────────────────────────────────
    #  黃色頂欄渲染 (row 0-15)
    # ─────────────────────────────────────────

    def draw_header(self, left_text: str = "", right_text: str = "") -> None:
        """繪製頂部黃色標題欄

        黃色區域 (0-15px) 渲染：左側文字 + 右側文字。
        文字 y 座標固定在 4，使文字在 16px 高欄中垂直置中。

        Args:
            left_text (str): 左側顯示的文字（如 App 名稱、狀態）
            right_text (str): 右側顯示的文字（如進度 "2/4"、時間）
        """
        y = 4  # 垂直置中於 16px 黃色區
        self._d.text(left_text, 2, y, 1)
        if right_text:
            rx = SCREEN_W - len(right_text) * 8 - 2
            self._d.text(right_text, rx, y, 1)

    def draw_header_centered(self, title: str) -> None:
        """繪製頂部黃色標題欄（置中文字）

        Args:
            title (str): 要置中顯示的標題文字
        """
        cx = (SCREEN_W - len(title) * 8) // 2
        self._d.text(title, cx, 4, 1)

    def draw_status_bar(
        self,
        wifi_connected: bool,
        ws_connected: bool,
        time_str: str = "",
        battery_pct: int | None = None,
        wifi_connecting: bool = False,
        ws_connecting: bool = False,
    ) -> None:
        """繪製系統狀態欄（三欄佈局，含連線動效與常亮分隔線）

        針對 0.96吋雙色 OLED 黃色區 (row 0-15) 設計。
        三欄佈局：
          ┌──────────┬────────────────┬──────────┐  y=0
          │[WiFi][WS]│    HH:MM       │ [█████ ] │  y=3
          │ 像素圖標  │  時間文字置中   │  電池圖示 │  y=11
          └──────────┴────────────────┴──────────┘  y=14
          ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  y=15 常亮分隔線

        WiFi 圖標動效說明（wifi_connecting=True 時）：
          三層弧形由下往上依次點亮，每幀間隔 350ms，循環：
            幀0: 只有內弧+圓點
            幀1: 內弧+中弧+圓點
            幀2: 全亮（≡ 已連接圖示）
            幀0: ...

        WS 圖標動效說明（ws_connecting=True 時）：
          整個插頭圖示以 500ms 週期頻閃。

        Args:
            wifi_connected (bool): Wi-Fi 已連線（靜態 On 圖示）
            ws_connected (bool): WebSocket 已連線（靜態 On 圖示）
            time_str (str): 時間字串，格式 "HH:MM"
            battery_pct (int | None): 電量百分比 0~100，None 表示不顯示
            wifi_connecting (bool): 正在嘗試連接 WiFi（啟用逐層動效）
            ws_connecting (bool): 正在嘗試連接 WS（啟用頻閃動效）
        """
        icon_y = 3  # 圖標/文字起始 y，使內容在 15px 高欄中視覺置中
        ticks = time.ticks_ms()

        # ── 左欄：WiFi 圖標 (x=2) ──
        if wifi_connected:
            wifi_icon_data = _WIFI_ON
        elif wifi_connecting:
            # 三幀動畫：350ms 切換一幀，循環 3 幀
            frame = (ticks // 350) % 3
            if frame == 0:
                wifi_icon_data = _WIFI_ANIM_0  # 只有內弧
            elif frame == 1:
                wifi_icon_data = _WIFI_ANIM_1  # 內弧 + 中弧
            else:
                wifi_icon_data = _WIFI_ON      # 全亮（幀 2）
        else:
            wifi_icon_data = _WIFI_OFF         # 靜態 X（斷線）
        self.draw_icon(wifi_icon_data, 2, icon_y, 8, 8)

        # ── 左欄：WS 圖標 (x=12) ──
        if ws_connected:
            ws_icon_data = _WS_ON
        elif ws_connecting:
            # 頻閃動畫：500ms 切換開/關
            ws_icon_data = _WS_ON if (ticks // 500) % 2 == 0 else _WS_BLANK
        else:
            ws_icon_data = _WS_OFF             # 靜態（無電線）
        self.draw_icon(ws_icon_data, 12, icon_y, 8, 8)

        # ── 中欄：時間置中 ──
        if time_str:
            tx = (SCREEN_W - len(time_str) * 8) // 2
            self._d.text(time_str, tx, icon_y + 1, 1)  # +1 使文字與圖標視覺對齊

        # ── 右欄：電池圖示 ──
        if battery_pct is not None:
            self._draw_battery_icon(106, icon_y, battery_pct)

        # ── 常亮分隔線（y=15，黃藍分區底邊）──
        self._d.hline(0, 15, SCREEN_W, 1)

    def _draw_battery_icon(self, x: int, y: int, pct: int) -> None:
        """繪製電池圖示

        電池本體 18×9 px + 右側凸頭 2×5 px。
        內部填充格數根據 pct 比例計算（5 級顯示）。

        Args:
            x (int): 電池圖示左上角 x 座標
            y (int): 電池圖示左上角 y 座標（建議 = icon_y = 3）
            pct (int): 電量百分比 0~100
        """
        bw = 18  # 本體寬度
        bh = 9   # 本體高度
        pct = max(0, min(100, pct))

        # 本體外框
        self._d.rect(x, y, bw, bh, 1)

        # 右側凸頭（正極端子），垂直置中於本體
        bump_h = 5
        bump_y = y + (bh - bump_h) // 2
        self._d.fill_rect(x + bw, bump_y, 2, bump_h, 1)

        # 內部填充（可用寬度 = bw-2 = 16px）
        fill_w = int(16 * pct / 100)
        if fill_w > 0:
            self._d.fill_rect(x + 1, y + 1, fill_w, bh - 2, 1)

    # ─────────────────────────────────────────
    #  藍色主內容區渲染 (row 16-63)
    # ─────────────────────────────────────────

    def draw_text(self, text: str, x: int, y: int, color: int = 1) -> None:
        """在指定位置繪製文字（1x 字型）

        Args:
            text (str): 要顯示的文字
            x (int): x 座標
            y (int): y 座標（應 >= 16 才位於藍色區）
            color (int): 1=亮, 0=暗
        """
        self._d.text(text, x, y, color)

    def draw_text_centered(self, text: str, y: int, color: int = 1) -> None:
        """繪製水平置中的文字

        Args:
            text (str): 要顯示的文字
            y (int): y 座標
            color (int): 1=亮, 0=暗
        """
        cx = (SCREEN_W - len(text) * 8) // 2
        self._d.text(text, max(0, cx), y, color)

    def draw_scaled_text(
        self, text: str, x: int, y: int, scale: int = 2
    ) -> None:
        """以指定倍率繪製放大文字（pixel-perfect 縮放）

        利用臨時 FrameBuffer 繪製文字後，逐像素放大輸出至主 buffer。
        常用於倒計時數字放大顯示。

        Args:
            text (str): 要放大顯示的文字
            x (int): 起始 x 座標
            y (int): 起始 y 座標
            scale (int): 縮放倍率 (2 或 3)
        """
        tw = len(text) * 8
        th = 8
        buf = bytearray((tw * th + 7) // 8)
        fbt = framebuf.FrameBuffer(buf, tw, th, framebuf.MONO_HLSB)
        fbt.fill(0)
        fbt.text(text, 0, 0, 1)
        for ty in range(th):
            for tx in range(tw):
                if fbt.pixel(tx, ty):
                    self._d.fill_rect(
                        x + tx * scale, y + ty * scale, scale, scale, 1
                    )

    def draw_scaled_text_centered(self, text: str, y: int, scale: int = 2) -> None:
        """繪製水平置中的放大文字

        Args:
            text (str): 要顯示的文字
            y (int): 起始 y 座標
            scale (int): 縮放倍率
        """
        tw = len(text) * 8 * scale
        x = max(0, (SCREEN_W - tw) // 2)
        self.draw_scaled_text(text, x, y, scale)

    def draw_hline(self, x: int, y: int, w: int, color: int = 1) -> None:
        """繪製水平線

        Args:
            x (int): 起始 x
            y (int): y 座標
            w (int): 長度
            color (int): 1=亮, 0=暗
        """
        self._d.hline(x, y, w, color)

    def draw_rect(self, x: int, y: int, w: int, h: int, color: int = 1) -> None:
        """繪製空心矩形

        Args:
            x (int): 左上角 x
            y (int): 左上角 y
            w (int): 寬度
            h (int): 高度
            color (int): 1=亮, 0=暗
        """
        self._d.rect(x, y, w, h, color)

    def draw_fill_rect(
        self, x: int, y: int, w: int, h: int, color: int = 1
    ) -> None:
        """繪製填充矩形

        Args:
            x (int): 左上角 x
            y (int): 左上角 y
            w (int): 寬度
            h (int): 高度
            color (int): 1=填充, 0=清除
        """
        self._d.fill_rect(x, y, w, h, color)

    def draw_icon(
        self,
        icon_data: bytearray,
        x: int,
        y: int,
        width: int = 16,
        height: int = 16,
    ) -> None:
        """繪製位圖圖標（MONO_HLSB 格式）

        Args:
            icon_data (bytearray): 圖標位圖資料
            x (int): 左上角 x 座標
            y (int): 左上角 y 座標
            width (int): 圖標寬度 (預設 16)
            height (int): 圖標高度 (預設 16)
        """
        # 利用記憶體位置 (id) 作為快取鍵值，避免依賴可變的 bytearray，
        # 並省去每 100ms 重新分配的 FrameBuffer 物件開銷。
        if not hasattr(self, "_fb_cache"):
            self._fb_cache = {}
        key = id(icon_data)
        fb = self._fb_cache.get(key)
        if not fb:
            fb = framebuf.FrameBuffer(icon_data, width, height, framebuf.MONO_HLSB)
            self._fb_cache[key] = fb
            
        self._d.blit(fb, x, y)

    def draw_round_rect(self, x, y, w, h, r, c=1):
        """繪製圓角矩形 (不填滿)"""
        if r <= 0:
            self._d.rect(x, y, w, h, c)
            return
        self._d.hline(x + r, y, w - 2 * r, c)
        self._d.hline(x + r, y + h - 1, w - 2 * r, c)
        self._d.vline(x, y + r, h - 2 * r, c)
        self._d.vline(x + w - 1, y + r, h - 2 * r, c)
        self._draw_circle_helper(x + r, y + r, r, 1, c)
        self._draw_circle_helper(x + w - r - 1, y + r, r, 2, c)
        self._draw_circle_helper(x + w - r - 1, y + h - r - 1, r, 4, c)
        self._draw_circle_helper(x + r, y + h - r - 1, r, 8, c)

    def draw_fill_round_rect(self, x, y, w, h, r, c=1):
        """繪製填滿的圓角矩形 (遮罩用)"""
        self._d.fill_rect(x + r, y, w - 2 * r, h, c)
        self._fill_circle_helper(x + r, y + r, r, 1, h - 2 * r - 1, c)
        self._fill_circle_helper(x + w - r - 1, y + r, r, 2, h - 2 * r - 1, c)

    def _draw_circle_helper(self, x0, y0, r, corner, c):
        f, ddF_x, ddF_y, x, y = 1 - r, 1, -2 * r, 0, r
        while x < y:
            if f >= 0: y, ddF_y, f = y - 1, ddF_y + 2, f + ddF_y + 2
            x, ddF_x, f = x + 1, ddF_x + 2, f + ddF_x
            if corner & 0x1:
                self._d.pixel(x0 - y, y0 - x, c); self._d.pixel(x0 - x, y0 - y, c)
            if corner & 0x2:
                self._d.pixel(x0 + x, y0 - y, c); self._d.pixel(x0 + y, y0 - x, c)
            if corner & 0x4:
                self._d.pixel(x0 + x, y0 + y, c); self._d.pixel(x0 + y, y0 + x, c)
            if corner & 0x8:
                self._d.pixel(x0 - x, y0 + y, c); self._d.pixel(x0 - y, y0 + x, c)

    def _fill_circle_helper(self, x0, y0, r, corner, delta, c):
        f, ddF_x, ddF_y, x, y = 1 - r, 1, -2 * r, 0, r
        while x < y:
            if f >= 0: y, ddF_y, f = y - 1, ddF_y + 2, f + ddF_y + 2
            x, ddF_x, f = x + 1, ddF_x + 2, f + ddF_x
            if corner & 0x1:
                self._d.vline(x0 - x, y0 - y, 2 * y + 1 + delta, c)
                self._d.vline(x0 - y, y0 - x, 2 * x + 1 + delta, c)
            if corner & 0x2:
                self._d.vline(x0 + x, y0 - y, 2 * y + 1 + delta, c)
                self._d.vline(x0 + y, y0 - x, 2 * x + 1 + delta, c)

    # ─────────────────────────────────────────
    #  進度條
    # ─────────────────────────────────────────

    def draw_progress_bar(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        progress: float,
    ) -> None:
        """繪製進度條

        Args:
            x (int): 左上角 x
            y (int): 左上角 y
            w (int): 總寬度
            h (int): 高度
            progress (float): 進度比例 0.0 ~ 1.0
        """
        # 外框
        self._d.rect(x, y, w, h, 1)
        # 填充進度
        fill_w = int((w - 2) * max(0.0, min(1.0, progress)))
        if fill_w > 0:
            self._d.fill_rect(x + 1, y + 1, fill_w, h - 2, 1)

    # ─────────────────────────────────────────
    #  通知橫幅 (閃爍提示用)
    # ─────────────────────────────────────────

    def draw_banner(self, text: str, y: int = 24) -> None:
        """在藍色區繪製反白通知橫幅

        以反白（白底黑字）方式凸顯重要訊息。

        Args:
            text (str): 要顯示的文字（最多 16 字元）
            y (int): y 座標（預設 24，位於藍色區上方）
        """
        txt = text[:16]
        w = len(txt) * 8 + 4
        bx = (SCREEN_W - w) // 2
        self._d.fill_rect(bx, y - 1, w, 11, 1)
        self._d.text(txt, bx + 2, y, 0)
