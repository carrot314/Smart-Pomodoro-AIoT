import machine
import time
import uasyncio as asyncio
import ujson
from apps import ENABLED_APPS
from libs.gui_utils import GUIUtils
from libs.ssd1306 import SSD1306_I2C


class AppManager:
    EXIT_THRESHOLD_MS = 3000

    def __init__(self):
        # 1. 讀取配置
        try:
            with open("config.json", "r") as f:
                self.config = ujson.load(f)
            self.debug = self.config.get("boot", {}).get("debug", False)
        except:
            self.config = {}
            self.debug = False

        # 2. 硬體初始化
        # SDA=21, SCL=22 是 ESP32 的預設 I2C 引腳
        try:
            i2c = machine.I2C(0, scl=machine.Pin(22), sda=machine.Pin(21))
            self.display = SSD1306_I2C(128, 64, i2c)
        except Exception as e:
            print("[SYS] Display init failed:", e)
            self.display = None

        self.btn_next = machine.Pin(13, machine.Pin.IN, machine.Pin.PULL_UP)
        self.btn_select = machine.Pin(4, machine.Pin.IN, machine.Pin.PULL_UP)

        # 3. 應用程式管理
        self.apps = {}  # {app_id: app_instance}
        self.all_apps_list = []
        self.current_app = None
        self.menu_index = 0
        self.in_menu = True
        self.bg_tasks = []

    def log(self, *args):
        if self.debug:
            print("[SYS DEBUG]", *args)

    def get_app(self, app_id):
        return self.apps.get(app_id.replace("_", "").lower())

    async def _init_apps(self):
        """實例化 App 並啟動背景任務"""
        raw_bg_ids = self.config.get("boot", {}).get("background_apps", [])
        bg_app_ids = [str(i).lower().replace("_", "") for i in raw_bg_ids]
        
        self.log("Target Background Apps:", bg_app_ids)

        for app_class in ENABLED_APPS:
            try:
                app_inst = app_class(self)
                app_id = app_class.__name__.lower().replace("_", "")
                self.apps[app_id] = app_inst
                self.all_apps_list.append(app_inst)
                self.log(f"Loaded: {app_id}")

                if app_id in bg_app_ids or app_id.replace("app", "") in bg_app_ids:
                    self.log(f"Starting background loop for {app_id}")
                    task = asyncio.create_task(self._safe_task(app_inst.on_background_loop(), f"BG_{app_id}"))
                    self.bg_tasks.append(task)
            except Exception as e:
                self.log(f"Failed to init app {app_class}: {e}")

    async def _safe_task(self, coro, name):
        """包裝協程以捕獲異常，防止整個系統崩潰"""
        try:
            await coro
        except Exception as e:
            print(f"[CRITICAL] Task {name} crashed: {e}")

    async def launch_app(self, app_inst):
        """切換 App 邏輯"""
        self.log(f"Launching {app_inst.name}...")
        try:
            if self.current_app:
                await self.current_app.stop()

            self.in_menu = False
            self.current_app = app_inst
            
            if self.display:
                self.display.fill(0)
                self.display.text("Loading...", 35, 30, 1)
                self.display.show()

            await app_inst.on_start()
            app_inst._loop_task = asyncio.create_task(self._safe_task(app_inst.on_loop(), app_inst.name))
            self.log(f"App {app_inst.name} is now active.")
        except Exception as e:
            self.log(f"Launch error: {e}")
            self.in_menu = True
            self.current_app = None

    async def exit_to_menu(self):
        self.log("Returning to menu")
        if self.current_app:
            await self.current_app.stop()
            self.current_app = None
        self.in_menu = True

    async def input_monitor(self):
        """精確的按鍵監控 (修正 ticks 調用)"""
        p4_pressed_start = 0

        while True:
            # Pin 13 (Next)
            if self.btn_next.value() == 0:
                await asyncio.sleep_ms(50)
                if self.btn_next.value() == 0:
                    self.log("Btn 13 Down")
                    if self.in_menu:
                        if self.all_apps_list:
                            self.menu_index = (self.menu_index + 1) % len(self.all_apps_list)
                    elif self.current_app:
                        self.current_app.handle_input(13)
                    while self.btn_next.value() == 0:
                        await asyncio.sleep_ms(50)

            # Pin 4 (Select / Exit)
            if self.btn_select.value() == 0:
                if p4_pressed_start == 0:
                    p4_pressed_start = time.ticks_ms()
                
                # 持續按下檢查長按
                duration = time.ticks_diff(time.ticks_ms(), p4_pressed_start)
                if not self.in_menu and duration > self.EXIT_THRESHOLD_MS:
                    self.log("Long press -> Exit")
                    await self.exit_to_menu()
                    p4_pressed_start = 0
                    while self.btn_select.value() == 0: await asyncio.sleep_ms(50)
            else:
                if p4_pressed_start > 0:
                    duration = time.ticks_diff(time.ticks_ms(), p4_pressed_start)
                    if duration < self.EXIT_THRESHOLD_MS:
                        self.log(f"Short press ({duration}ms)")
                        if self.in_menu:
                            if self.all_apps_list:
                                await self.launch_app(self.all_apps_list[self.menu_index])
                        elif self.current_app:
                            self.current_app.handle_input(4)
                    p4_pressed_start = 0

            await asyncio.sleep_ms(20)

    async def render_loop(self):
        while True:
            if self.in_menu and self.display:
                self.display.fill(0)
                
                # 1. 獲取當前時間 (HH:MM)
                lt = time.localtime()
                time_str = "{:02d}:{:02d}".format(lt[3], lt[4])

                # 2. 獲取狀態並繪製狀態欄
                wifi = self.get_app("wifiapp")
                ws = self.get_app("wsapp")
                
                w_con = wifi.is_connected if wifi else False
                s_con = ws.is_connected if ws else False
                
                GUIUtils.draw_status_bar(self.display, w_con, s_con, time_str)

                # 3. 繪製菜單內容
                if self.all_apps_list:
                    app = self.all_apps_list[self.menu_index]
                    GUIUtils.draw_icon(self.display, app.icon, 56, 20)
                    name_x = (128 - len(app.name) * 8) // 2
                    self.display.text(app.name, name_x, 42, 1)
                    self.display.text("<", 10, 30, 1)
                    self.display.text(">", 110, 30, 1)
                
                self.display.show()
            await asyncio.sleep_ms(100)

    async def run(self):
        print("[SYS] Starting Service...")
        await self._init_apps()
        await asyncio.gather(self.input_monitor(), self.render_loop())


def main():
    manager = AppManager()
    try:
        asyncio.run(manager.run())
    except Exception as e:
        print("[SYS] Main loop error:", e)
        machine.reset()

if __name__ == "__main__":
    main()
