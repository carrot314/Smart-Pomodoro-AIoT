import asyncio

import ujson
from base_app import BaseApp
from display_manager import DisplayManager


class SettingsApp(BaseApp):
    """自啟動管理應用程式。

    針對 0.96 吋雙色 OLED 優化。
    """

    name = "Settings"
    # 精心設計的 16x16 齒輪圖標
    # icon = bytearray(
    #     [
    #         0x03, 0xC0, 0x0F, 0xF0, 0x1C, 0x38, 0x38, 0x1C,
    #         0x33, 0xCC, 0x67, 0xE6, 0x4F, 0xF2, 0x4C, 0x32,
    #         0x4C, 0x32, 0x4F, 0xF2, 0x67, 0xE6, 0x33, 0xCC,
    #         0x38, 0x1C, 0x1C, 0x38, 0x0F, 0xF0, 0x03, 0xC0,
    #     ]
    # )

    def __init__(self, manager):
        super().__init__(manager)
        self.menu_items = ["Wifi ", "WS "]
        self.selected_idx = 0
        self.config = {}
        self._need_redraw = True  # UI 刷新旗標
        self._load_config()

    def _load_config(self):
        try:
            with open("config.json") as f:
                self.config = ujson.load(f)
            # 確保結構存在
            if "boot" not in self.config:
                self.config["boot"] = {"background_apps": []}
        except:
            self.config = {"boot": {"background_apps": []}}

    def _save_config(self):
        try:
            bg_apps = self.config["boot"]["background_apps"]
            # 建立有序列表
            ordered = []
            if "wifiapp" in bg_apps:
                ordered.append("wifiapp")
            if "wsapp" in bg_apps:
                ordered.append("wsapp")

            # 加入其他非 Wifi/WS 的背景 App
            for app in bg_apps:
                if app not in ["wifiapp", "wsapp"]:
                    ordered.append(app)

            self.config["boot"]["background_apps"] = ordered

            with open("config.json", "w") as f:
                ujson.dump(self.config, f)
            self.log("Boot config saved.")
        except Exception as e:
            self.log(f"Save config error: {e}")

    def is_boot_enabled(self, app_id: str) -> bool:
        bg_apps = self.config.get("boot", {}).get("background_apps", [])
        return app_id in bg_apps

    def toggle_boot(self, app_id: str):
        bg_apps = self.config["boot"]["background_apps"]

        if app_id in bg_apps:
            bg_apps.remove(app_id)
            if app_id == "wifiapp" and "wsapp" in bg_apps:
                bg_apps.remove("wsapp")
        else:
            bg_apps.append(app_id)
            if app_id == "wsapp" and "wifiapp" not in bg_apps:
                bg_apps.append("wifiapp")

        self._save_config()
        self._need_redraw = True

    def handle_input(self, button_id: int, is_long_press: bool = False) -> None:
        """處理按鈕輸入。
        button_id: 16 (左), 17 (右)
        """
        if is_long_press:
            return

        if button_id == 16:  # Left: 切換選中項
            self.selected_idx = (self.selected_idx + 1) % len(self.menu_items)
            self._need_redraw = True
            self.log(f"Settings: item {self.selected_idx} selected")
        elif button_id == 17:  # Right: Toggle 狀態
            target_id = "wifiapp" if self.selected_idx == 0 else "wsapp"
            self.toggle_boot(target_id)
            self.log(f"Settings: toggled {target_id}")

    async def on_loop(self) -> None:
        dm = DisplayManager(self.manager.display)
        self.log("Settings loop started")

        while True:
            # 僅在需要時重繪，減少 I2C 負載
            if self._need_redraw:
                dm.clear()

                # ── 黃色區域 (y: 0-15) ──
                dm.draw_header_centered("BOOT OPTIONS")

                # ── 藍色區域 (y: 16-63) ──
                for i, item in enumerate(self.menu_items):
                    app_id = "wifiapp" if i == 0 else "wsapp"
                    enabled = self.is_boot_enabled(app_id)

                    # 計算 y 座標，確保在藍色區內
                    # 第一項 y=22, 第二項 y=38
                    y_pos = 22 + (i * 16)

                    # 繪製游標
                    if i == self.selected_idx:
                        dm.draw_text(">", 4, y_pos)
                        # 反白顯示當前選中項 (可選，這裡先用文字顏色區分)

                    dm.draw_text(item, 18, y_pos)

                    # 狀態開關顯示
                    status_text = "[ ON ]" if enabled else "[ OFF ]"
                    dm.draw_text(status_text, 82, y_pos)

                # 底部導覽提示 (y: 54)
                dm.draw_text_centered("Next/Change", 54)

                dm.commit()
                self._need_redraw = False

            await asyncio.sleep_ms(100)
