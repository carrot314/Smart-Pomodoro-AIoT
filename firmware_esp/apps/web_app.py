
import machine
from lib.base_app import BaseApp
from lib.common import load_config


class WebApp(BaseApp):
    """提供本地 Web 基本設定介面的應用程式。
    
    啟用時會開啟專屬 AP 熱點與簡易 HTTP 伺服器，讓使用者設定包含 Wi-Fi、番茄鐘等各項系統參數。
    """
    name = "Web Config"
    
    # 24x24 大圖標 (代表 Web)
    icon = bytearray(
        [
            0x00, 0x00, 0x00, 0x00, 0xFE, 0x00, 0x03, 0x55, 0x80, 0x0C, 0x92, 0x60, 
            0x11, 0x11, 0x10, 0x22, 0x10, 0x88, 0x3F, 0xFF, 0xF8, 0x44, 0x10, 0x44, 
            0x44, 0x10, 0x44, 0x88, 0x10, 0x22, 0x88, 0x10, 0x02, 0xFF, 0xFF, 0x38, 
            0xFF, 0xFE, 0x70, 0x88, 0x10, 0xE0, 0x88, 0x10, 0xE1, 0x44, 0x10, 0xF3, 
            0x44, 0x10, 0xFF, 0x3F, 0xF9, 0xFE, 0x22, 0x13, 0xFC, 0x11, 0x07, 0xC0, 
            0x0C, 0x8F, 0x80, 0x03, 0x4B, 0x00, 0x00, 0xEE, 0x00, 0x00, 0x00, 0x00
        ]
    )
    
    # 16x16 小圖標
    icon_small = bytearray(
        [
            0x00, 0x00, 0x07, 0xC0, 0x19, 0x30, 0x21, 0x08, 
            0x3F, 0xF8, 0x41, 0x04, 0x81, 0x02, 0xFF, 0xFE, 
            0xFF, 0xFE, 0x81, 0x02, 0x41, 0x04, 0x3F, 0xF8, 
            0x21, 0x08, 0x19, 0x30, 0x07, 0xC0, 0x00, 0x00
        ]
    )

    def __init__(self, manager) -> None:
        """初始化 WebApp 參數。

        Args:
            manager (AppManager): 系統管理員實例的參考。
        """
        super().__init__(manager)
        self.server_socket = None
        self.ap_active = False

    def _url_decode(self, s: str) -> str:
        """執行 URL 參數解碼（Percent-encoding decode）。

        Args:
            s (str): 已編碼的原始字串。

        Returns:
            str: 轉碼成一般字元（如 UTF-8 中文或特殊符號）的明文字串。
        """
        res = s.replace("+", " ")
        parts = res.split("%")
        if len(parts) == 1:
            return res
        decoded = parts[0]
        for part in parts[1:]:
            try:
                decoded += chr(int(part[:2], 16)) + part[2:]
            except Exception:
                decoded += "%" + part
        return decoded

    def _get_html(self) -> str:
        """讀取目前配置並結合 HTML 範本生成設定頁面。

        Returns:
            str: 完整的設定網頁 HTML 原碼。
        """
        conf = load_config()

        t = conf.get("info", {}).get("type", "pomodoro")
        s_pomo = "selected" if t == "pomodoro" else ""
        s_cam = "selected" if t == "camera" else ""
        s_oth = "selected" if t == "other" else ""

        is_dbg = "checked" if conf.get("boot", {}).get("debug", True) else ""

        html_template = """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>ESP32 管理後台</title>
    <style>
        body {{ font-family: sans-serif; background: #f4f7f6; padding: 20px; }}
        .container {{ max-width: 500px; margin: auto; background: white; padding: 20px; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        fieldset {{ border: 1px solid #ddd; border-radius: 8px; margin-bottom: 15px; padding: 15px; }}
        legend {{ font-weight: bold; color: #007bff; padding: 0 5px; }}
        .row {{ margin-bottom: 10px; }}
        label {{ display: block; font-size: 13px; color: #666; margin-bottom: 4px; }}
        input, select {{ width: 100%; padding: 8px; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; }}
        .check-row {{ display: flex; align-items: center; gap: 8px; margin-top: 10px; }}
        button {{ width: 100%; padding: 12px; background: #28a745; color: white; border: none; border-radius: 6px; font-size: 16px; cursor: pointer; }}
    </style>
</head>
<body>
    <div class="container">
        <h3>設備配置 (目前狀態)</h3>
        <form action="/set" method="POST">
            <fieldset>
                <legend>網路與伺服器</legend>
                <div class="row"><label>WiFi SSID</label><input type="text" name="ssid" value="{ssid}"></div>
                <div class="row"><label>WiFi 密碼</label><input type="password" name="pwd" value="{pwd}"></div>
                <div class="row"><label>Server URL</label><input type="text" name="srv_url" value="{srv_url}"></div>
                <div class="row"><label>Server Port (留空或填寫)</label><input type="text" name="srv_port" value="{srv_port}"></div>
            </fieldset>

            <fieldset>
                <legend>番茄鐘 (分鐘)</legend>
                <div class="row"><label>學習時間</label><input type="number" name="p_learn" value="{p_learn}"></div>
                <div class="row"><label>短暫休息</label><input type="number" name="p_s_rest" value="{p_s_rest}"></div>
            </fieldset>

            <fieldset>
                <legend>系統</legend>
                <div class="row">
                    <label>設備類型</label>
                    <select name="inf_type">
                        <option value="pomodoro" {s_pomo}>番茄鐘</option>
                        <option value="camera" {s_cam}>攝影機</option>
                        <option value="other" {s_oth}>其他</option>
                    </select>
                </div>
                <input type="hidden" name="form_submitted" value="1">
                <div class="check-row">
                    <input type="checkbox" name="boot_dbg" id="dbg" {is_dbg}>
                    <label for="dbg">啟用 Debug 模式</label>
                </div>
            </fieldset>
            <button type="submit">儲存並重啟設備</button>
        </form>
    </div>
</body>
</html>"""

        srv_port_str = "" if conf.get("server", {}).get("port") is None else str(conf.get("server", {}).get("port"))
        
        p = conf.get("pomodoro", {})

        return html_template.format(
            ssid=conf.get("wifi", {}).get("ssid", ""),
            pwd=conf.get("wifi", {}).get("password", ""),
            srv_url=conf.get("server", {}).get("url", ""),
            srv_port=srv_port_str,
            p_learn=p.get("learning_t", 25),
            p_s_rest=p.get("short_rest_t", 5),
            s_pomo=s_pomo,
            s_cam=s_cam,
            s_oth=s_oth,
            is_dbg=is_dbg,
        )

    async def on_start(self) -> None:
        """應用程式進入點。
        
        寫入 `web_config.flag` 檔案並重啟設備。
        下次開機時 `main.py` 會攔截此 flag 並進入無干擾的獨立 `standalone_web` 環境。
        """
        import time

        from lib.display_manager import DisplayManager
        
        dm = DisplayManager(self.manager.display)
        dm.clear()
        dm.draw_header_centered("Web Config")
        dm.draw_text_centered("Rebooting...", 36)
        dm.commit()

        try:
            with open("web_config.flag", "w") as f:
                f.write("1")
        except Exception as e:
            self.log(f"無法寫入 Flag: {e}")

        # 給畫面一點時間顯示
        time.sleep(0.5)
        machine.reset()

    async def on_stop(self) -> None:
        pass
        
    async def on_loop(self) -> None:
        pass


