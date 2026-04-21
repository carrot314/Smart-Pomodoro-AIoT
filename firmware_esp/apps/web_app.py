import socket

import machine
import network
import uasyncio as asyncio
from lib.base_app import BaseApp
from lib.common import load_config, save_config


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

        啟動 WLAN AP 熱點與 Socket 連線監聽。
        """
        from lib.display_manager import DisplayManager
        dm = DisplayManager(self.manager.display)
        dm.clear()
        dm.draw_header_centered("Web Config")
        dm.draw_text_centered("Loading AP...", 36)
        dm.commit()

        # 啟動 AP (熱點)
        ap = network.WLAN(network.AP_IF)
        ap.active(True)
        ap.config(essid="Pomodoro-Config")
        self.ap_active = True
        
        # 開啟 Server Socket
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(("", 80))
        self.server_socket.listen(1)
        # 設定為非阻塞，以免卡死事件循環
        self.server_socket.setblocking(False)

        ip = ap.ifconfig()[0]
        self.log("AP started. IP:", ip)
        
        # 更新顯示
        dm.clear()
        dm.draw_header_centered("Web Config")
        dm.draw_text_centered(f"{ip}", 30)
        dm.draw_text_centered("Connect AP", 45)
        dm.commit()

    async def on_stop(self) -> None:
        """應用程式結束點。

        安全關閉 Socket 連線與 AP，釋放硬體資源。
        """
        self.log("Stopping WebApp...")
        if self.server_socket:
            try:
                self.server_socket.close()
            except Exception:
                pass
            self.server_socket = None
        if self.ap_active:
            ap = network.WLAN(network.AP_IF)
            ap.active(False)
            self.ap_active = False

    async def async_sendall(self, conn, data: bytes) -> bool:
        """於非阻塞模式下分塊發送數據。

        防止因單一 Socket 緩衝區滿溢而阻塞整個系統的協程事件調度。

        Args:
            conn (socket): 對外連接的 Socket 實例。
            data (bytes): 欲送出的字節資料陣列。

        Returns:
            bool: 是否成功傳送全數資料。
        """
        conn.setblocking(False)
        total_sent = 0
        timeout = 50  # 最大等待 5.0 秒
        while total_sent < len(data) and timeout > 0:
            try:
                # 視系統底層 buffersize，一次可能送出數百至上千 bytes
                sent = conn.send(data[total_sent:])
                if sent > 0:
                    total_sent += sent
            except OSError as e:
                if e.args[0] == 11:  # EAGAIN
                    pass
                else:
                    raise
            
            if total_sent < len(data):
                await asyncio.sleep_ms(100)
                timeout -= 1
        return total_sent == len(data)

    async def handle_conn(self, conn, addr) -> None:
        """非同步處理個別客戶端的 HTTP 請求連線。

        Args:
            conn (socket): 接收到的客戶端對象。
            addr (tuple): 客戶端的網路位址資訊。
        """
        try:
            conn.setblocking(False)
            timeout = 20  # 最大等待 2.0 秒
            request_bytes = b""
            
            # 非同步等待客戶端發送資料
            while timeout > 0:
                try:
                    chunk = conn.recv(2048)
                    if chunk == b"":
                        break  # 連線已關閉
                    request_bytes += chunk
                    # 只要收到資料即中斷 (簡單的 HTTP 請求處理)
                    if len(request_bytes) > 0:
                        break
                except OSError as e:
                    # 11: EAGAIN
                    if e.args[0] == 11:
                        pass
                    else:
                        raise
                
                await asyncio.sleep_ms(100)
                timeout -= 1
                
            if not request_bytes:
                return

            try:
                request = request_bytes.decode("utf-8")
            except Exception:
                # 預防解碼失敗
                request = ""

            # 不使用 setblocking(True)，改用非同步的 async_sendall
            conn.setblocking(False)

            if "POST /set" in request:
                parts = request.split("\r\n\r\n")
                if len(parts) > 1:
                    body = parts[1]
                    raw_params = {
                        pair.split("=")[0]: pair.split("=")[1]
                        for pair in body.split("&")
                        if "=" in pair
                    }
                    decoded_params = {k: self._url_decode(v) for k, v in raw_params.items()}

                    if save_config(decoded_params):
                        response = "HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\n\r\n"
                        response += "<h2>設定成功！</h2><p>系統重啟中...</p>"
                        await self.async_sendall(conn, response.encode("utf-8"))
                        conn.close()
                        await asyncio.sleep(2)
                        machine.reset()
            elif "GET /" in request:
                response = "HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\n\r\n"
                response += self._get_html()
                await self.async_sendall(conn, response.encode("utf-8"))
                
        except Exception as e:
            self.log(f"Handle conn error {addr}: {e}")
        finally:
            try:
                conn.close()
            except Exception:
                pass

    async def on_loop(self):
        """WebApp 在前台的持續主循環。

        負責每隔 50ms 檢查是否有新的 TCP Socket 請求，一旦有連線，
        即刻將其外包派遞給 `handle_conn` 非同步處理。
        """
        while True:
            if not self.server_socket:
                await asyncio.sleep_ms(100)
                continue
                
            try:
                conn, addr = self.server_socket.accept()
                # 收到連線後，立刻丟進協程背景處理，不要阻塞主迴圈
                asyncio.create_task(self.handle_conn(conn, addr))
            except OSError:
                # 沒有新連線時會發出 OSError (EAGAIN)
                pass
                
            await asyncio.sleep_ms(50)
