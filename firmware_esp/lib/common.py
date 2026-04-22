"""共用工具模組

提供全域日誌控制與伺服器 URL 組裝等通用功能，
供 firmware_esp 各 App 模組共同使用。
"""

import ujson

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
