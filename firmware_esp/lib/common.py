"""共用工具模組

提供全域日誌控制與伺服器 URL 組裝等通用功能，
供 firmware_esp 各 App 模組共同使用。
"""

import tm1637
import ujson
from machine import PWM, Pin

# ---------------------------------------------------------------------------
# 日誌 (Logging)
# ---------------------------------------------------------------------------

_DEBUG_ENABLED = False


def init_logger(debug: bool) -> None:
    """初始化全域日誌打印狀態。

    Args:
        debug (bool): 若為 True，則啟用 DEBUG 輸出。
    """
    global _DEBUG_ENABLED
    _DEBUG_ENABLED = debug


def log(*args: object) -> None:
    """全域共用日誌函數，僅於 debug 模式下輸出。

    Args:
        *args (object): 任意數量的輸出值，與 print() 行為一致。
    """
    if _DEBUG_ENABLED:
        print("[DEBUG]", *args)


# ---------------------------------------------------------------------------
# 伺服器設定 (Server Configuration)
# ---------------------------------------------------------------------------


def get_server_config() -> tuple:
    """從 config.json 讀取並清理伺服器的 host 與 port。

    Returns:
        tuple[str, int | None]: (清理後的 host, port)。
            若讀取失敗或欄位不存在，host 為空字串，port 為 None。
    """
    try:
        with open("config.json") as f:
            config = ujson.load(f)
        host = config.get("server", {}).get("url", "")
        port = config.get("server", {}).get("port") or None
    except Exception:
        host = ""
        port = None

    if host:
        host = host.replace("http://", "").replace("https://", "").strip("/")

    return host, port


def build_server_url(protocol: str, path: str = "") -> str:
    """組裝完整的伺服器 URL。

    從 config.json 讀取設定，依照協議與路徑安全地拼接 URL。
    若 port 為 None、0 或空字串，則不附加端口號。

    Args:
        protocol (str): 協議前綴，如 ``'http'`` 或 ``'ws'``。
        path (str): 附加路徑；開頭有無 ``'/'`` 皆可，預設為空字串。

    Returns:
        str: 組合後的完整 URL。
    """
    host, port = get_server_config()

    base_url = f"{protocol}://{host}:{port}" if port else f"{protocol}://{host}"

    if path:
        if not path.startswith("/"):
            path = "/" + path
        return f"{base_url}{path}"

    return base_url


# ---------------------------------------------------------------------------
# 全域配置讀寫 (Settings/Config)
# ---------------------------------------------------------------------------


def load_config() -> dict:
    """讀取並回傳系統配置 (config.json)

    若檔案不存在或損壞，則回傳具有預設結構的字典。

    Returns:
        dict: 包含了 wifi, server, info, boot, pomodoro 等區塊的配置字典。
    """
    try:
        with open("config.json") as f:
            return ujson.load(f)
    except Exception:
        return {
            "wifi": {"ssid": "", "password": ""},
            "server": {"url": "smart-pomodoro.com", "port": None, "timeout": 5},
            "info": {"type": "pomodoro", "key": ""},
            "boot": {"debug": True},
            "pomodoro": {
                "learning_t": 25,
                "short_rest_t": 5,
                "long_rest_t": 15,
                "long_rest_interval": 4,
                "target_count": 4,
            },
        }


def save_config(new_data: dict) -> bool:
    """更新並儲存系統配置 (config.json)

    依據傳入的表單數據 (new_data) 更新配置，其餘未提及欄位保持原樣。

    Args:
        new_data (dict): 包含更新項目的字典。通常來自 WebForm 提交的資料。

    Returns:
        bool: 儲存成功回傳 True，否則回傳 False。
    """
    try:
        current_config = load_config()

        if "ssid" in new_data:
            current_config.setdefault("wifi", {})["ssid"] = new_data["ssid"]
        if "pwd" in new_data:
            current_config.setdefault("wifi", {})["password"] = new_data["pwd"]

        if "srv_url" in new_data:
            current_config.setdefault("server", {})["url"] = new_data["srv_url"]

        if "srv_port" in new_data:
            try:
                if new_data["srv_port"]:
                    current_config.setdefault("server", {})["port"] = int(
                        new_data["srv_port"]
                    )
                else:
                    current_config.setdefault("server", {})["port"] = None
            except Exception:
                pass

        if "inf_type" in new_data:
            current_config.setdefault("info", {})["type"] = new_data["inf_type"]

        if "boot_dbg" in new_data:
            current_config.setdefault("boot", {})["debug"] = (
                True if new_data["boot_dbg"] == "on" else False
            )
        elif new_data:
            # If form was submitted but checkbox wasn't checked, it might be off.
            # Only do this if we are certain it's a full form save.
            current_config.setdefault("boot", {})["debug"] = False

        p = current_config.setdefault("pomodoro", {})
        if "p_learn" in new_data:
            try:
                p["learning_t"] = int(new_data["p_learn"])
            except Exception:
                pass
        if "p_s_rest" in new_data:
            try:
                p["short_rest_t"] = int(new_data["p_s_rest"])
            except Exception:
                pass

        with open("config.json", "w") as f:
            ujson.dump(current_config, f)
        return True
    except Exception as e:
        log(f"Save Config Error: {e}")
        return False


# 建立調色類別
class RGBLed:
    """提供 RGB LED 的硬體控制介面。"""

    def __init__(self, pins=(25, 26, 27), freq=1000) -> None:
        """初始化 PWM 引腳並設定頻率。

        Args:
            pins (tuple): RGB LED 的腳位設定 (預設為 (25, 26, 27))
            freq (int): PWM 控制頻率 (預設 1000Hz)
        """
        self.pin_r = PWM(Pin(pins[0]))
        self.pin_g = PWM(Pin(pins[1]))
        self.pin_b = PWM(Pin(pins[2]))

        self.pin_r.freq(freq)
        self.pin_g.freq(freq)
        self.pin_b.freq(freq)
        self.set_color(0, 0, 0)

    def set_color(self, r: int, g: int, b: int) -> None:
        """設定 RGB LED 顏色。

        Args:
            r (int): 紅色值 (0~255)
            g (int): 綠色值 (0~255)
            b (int): 藍色值 (0~255)
        """
        duty_r = int((r / 255) * 65535)
        duty_g = int((g / 255) * 65535)
        duty_b = int((b / 255) * 65535)

        self.pin_r.duty_u16(duty_r)
        self.pin_g.duty_u16(duty_g)
        self.pin_b.duty_u16(duty_b)

    def deinit(self) -> None:
        """釋放 PWM 硬體資源。"""
        self.pin_r.deinit()
        self.pin_g.deinit()
        self.pin_b.deinit()




class Display:
    def __init__(self, pins=(13, 4), brightness: int = 3) -> None:
        self.device = tm1637.TM1637(clk=Pin(pins[0]), dio=Pin(pins[1]))
        self.device.brightness(brightness)

    def show(self, text: str) -> None:
        self.device.show(text)

    def number(self, num: int) -> None:
        self.device.number(num)

    def numbers(self, num1: int, num2: int, colon: bool = True) -> None:
        self.device.numbers(num1, num2, colon)

    def scroll(self, text: str, delay: int = 250) -> None:
        self.device.scroll(text, delay)

    def clear(self) -> None:
        self.device.write([0, 0, 0, 0])

    def temperature(self, temp: int) -> None:
        self.device.temperature(temp)

    def deinit(self) -> None:
        self.device.write([0, 0, 0, 0])
