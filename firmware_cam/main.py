import machine
import uasyncio as asyncio
import ujson
from apps import ENABLED_APPS


class AppManager:
    """ESP32-CAM 應用管理器（無 UI 版本）

    與 firmware_esp 版本架構一致，但移除了顯示器、按鍵和菜單相關邏輯。
    專注於背景服務的生命週期調度。
    """

    def __init__(self):
        # 1. 讀取配置
        try:
            with open("config.json", "r") as f:
                self.config = ujson.load(f)
            self.debug = self.config.get("boot", {}).get("debug", False)
        except:
            self.config = {}
            self.debug = False

        # 2. 應用程式管理
        self.apps = {}  # {app_id: app_instance}
        self.all_apps_list = []
        self.bg_tasks = []

    def log(self, *args):
        """除錯日誌輸出"""
        if self.debug:
            print("[SYS DEBUG]", *args)

    def get_app(self, app_id):
        """透過 App ID 取得實例

        Args:
            app_id (str): 應用識別碼（不區分大小寫和底線）

        Returns:
            BaseApp | None: App 實例，找不到則回傳 None
        """
        return self.apps.get(app_id.replace("_", "").lower())

    async def _init_apps(self):
        """實例化 App 並按照配置啟動背景任務"""
        raw_bg_ids = self.config.get("boot", {}).get("background_apps", [])
        bg_app_ids = [str(i).lower().replace("_", "") for i in raw_bg_ids]

        self.log("目標背景 Apps:", bg_app_ids)

        for app_class in ENABLED_APPS:
            try:
                app_inst = app_class(self)
                app_id = app_class.__name__.lower().replace("_", "")
                self.apps[app_id] = app_inst
                self.all_apps_list.append(app_inst)
                self.log(f"已載入: {app_id}")

                if app_id in bg_app_ids or app_id.replace("app", "") in bg_app_ids:
                    self.log(f"啟動背景服務: {app_id}")
                    task = asyncio.create_task(
                        self._safe_task(app_inst.on_background_loop(), f"BG_{app_id}")
                    )
                    self.bg_tasks.append(task)
            except Exception as e:
                self.log(f"初始化 App 失敗 {app_class}: {e}")

    async def _safe_task(self, coro, name):
        """包裝協程以捕獲異常，防止整個系統崩潰

        Args:
            coro: 要執行的協程
            name (str): 任務名稱（用於日誌）
        """
        try:
            await coro
        except Exception as e:
            print(f"[CRITICAL] 任務 {name} 崩潰: {e}")

    async def run(self):
        """系統主入口：初始化所有 App 並保持運行"""
        print("[SYS] 啟動服務...")
        await self._init_apps()

        # 無 UI 版本：只需等待背景任務
        # 使用一個常駐循環保持事件迴圈運行
        while True:
            await asyncio.sleep(3600)


def main():
    manager = AppManager()
    try:
        asyncio.run(manager.run())
    except Exception as e:
        print("[SYS] 主循環錯誤:", e)
        machine.reset()


if __name__ == "__main__":
    main()
