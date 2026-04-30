import json
import os
import socket
import time

import machine
import network

CONFIG_FILE = "config.json"


# --- 1. 工具函式：URL 解碼 ---
def url_decode(s):
    res = s.replace("+", " ")
    parts = res.split("%")
    if len(parts) == 1:
        return res
    decoded = parts[0]
    for part in parts[1:]:
        try:
            decoded += chr(int(part[:2], 16)) + part[2:]
        except:
            decoded += "%" + part
    return decoded


# --- 2. 檔案讀寫邏輯 ---
def load_config():
    try:
        with open(CONFIG_FILE) as f:
            return json.load(f)
    except:
        # 若檔案不存在，回傳基本結構
        return {
            "wifi": {"ssid": "", "password": ""},
            "server": {"url": "", "port": None, "timeout": 5},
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


def save_config(new_data):
    try:
        # 讀取現有的，確保沒在表單裡的欄位 (如 info.key) 不會遺失
        current_config = load_config()

        # 更新各區塊
        current_config["wifi"]["ssid"] = new_data.get(
            "ssid", current_config["wifi"]["ssid"]
        )
        current_config["wifi"]["password"] = new_data.get(
            "pwd", current_config["wifi"]["password"]
        )

        current_config["server"]["url"] = new_data.get(
            "srv_url", current_config["server"]["url"]
        )
        current_config["server"]["port"] = int(new_data.get("srv_port", 8080))
        current_config["server"]["timeout"] = int(new_data.get("srv_tout", 5))

        current_config["info"]["type"] = new_data.get(
            "inf_type", current_config["info"]["type"]
        )
        current_config["boot"]["debug"] = (
            True if new_data.get("boot_dbg") == "on" else False
        )

        def safe_int(val, default):
            try:
                return int(val)
            except Exception:
                return default

        p = current_config["pomodoro"]
        p["learning_t"] = safe_int(new_data.get("p_learn"), p.get("learning_t", 25))
        p["short_rest_t"] = safe_int(new_data.get("p_s_rest"), p.get("short_rest_t", 5))
        p["long_rest_t"] = safe_int(new_data.get("p_l_rest"), p.get("long_rest_t", 15))
        p["long_rest_interval"] = safe_int(new_data.get("p_l_int"), p.get("long_rest_interval", 4))
        p["target_count"] = safe_int(new_data.get("p_target"), p.get("target_count", 4))
        p["max_offline_records"] = safe_int(new_data.get("p_max_off"), p.get("max_offline_records", 10))

        p["buzzer_start"] = str(new_data.get("b_start", p.get("buzzer_start", "1350")))
        p["buzzer_finish"] = str(new_data.get("b_fin", p.get("buzzer_finish", "135565310")))
        p["buzzer_short_rest"] = str(new_data.get("b_s_rest", p.get("buzzer_short_rest", "530")))
        p["buzzer_long_rest"] = str(new_data.get("b_l_rest", p.get("buzzer_long_rest", "53530")))
        p["buzzer_work"] = str(new_data.get("b_work", p.get("buzzer_work", "350")))

        with open(CONFIG_FILE, "w") as f:
            json.dump(current_config, f)
        return True
    except Exception as e:
        print("Save Config Error:", e)
        return False


# --- 3. 生成動態網頁內容 ---
def get_html():
    conf = load_config()

    # 處理下拉選單 selected 狀態
    t = conf["info"].get("type", "pomodoro")
    s_pomo = "selected" if t == "pomodoro" else ""
    s_cam = "selected" if t == "camera" else ""
    s_oth = "selected" if t == "other" else ""

    # 處理 Checkbox checked 狀態
    is_dbg = "checked" if conf["boot"].get("debug", True) else ""

    # 注意：CSS 中的 { } 必須寫成 {{ }} 否則 format 會報錯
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
        <form action="/setting" method="POST">
            <fieldset>
                <legend>網路與伺服器</legend>
                <div class="row"><label>WiFi SSID</label><input type="text" name="ssid" value="{ssid}"></div>
                <div class="row"><label>WiFi 密碼</label><input type="password" name="pwd" value="{pwd}"></div>
                <div class="row"><label>Server URL</label><input type="text" name="srv_url" value="{srv_url}"></div>
            </fieldset>

            <fieldset>
                <legend>番茄鐘 (分鐘)</legend>
                <div class="row"><label>學習時間</label><input type="number" min="1" name="p_learn" value="{p_learn}"></div>
                <div class="row"><label>短暫休息</label><input type="number" min="1" name="p_s_rest" value="{p_s_rest}"></div>
                <div class="row"><label>長休息</label><input type="number" min="1" name="p_l_rest" value="{p_l_rest}"></div>
                <div class="row"><label>長休息間隔 (次)</label><input type="number" min="1" name="p_l_int" value="{p_l_int}"></div>
                <div class="row"><label>目標次數</label><input type="number" min="1" name="p_target" value="{p_target}"></div>
            </fieldset>

            <fieldset>
                <legend>進階與蜂鳴器</legend>
                <div class="row"><label>最大離線紀錄數</label><input type="number" min="1" name="p_max_off" value="{p_max_off}"></div>
                <div class="row"><label>蜂鳴器: 啟動頻率序列</label><input type="text" pattern="[0-9]*" title="只能為純數字字串" name="b_start" value="{b_start}"></div>
                <div class="row"><label>蜂鳴器: 結束頻率序列</label><input type="text" pattern="[0-9]*" title="只能為純數字字串" name="b_fin" value="{b_fin}"></div>
                <div class="row"><label>蜂鳴器: 短休息</label><input type="text" pattern="[0-9]*" title="只能為純數字字串" name="b_s_rest" value="{b_s_rest}"></div>
                <div class="row"><label>蜂鳴器: 長休息</label><input type="text" pattern="[0-9]*" title="只能為純數字字串" name="b_l_rest" value="{b_l_rest}"></div>
                <div class="row"><label>蜂鳴器: 復工</label><input type="text" pattern="[0-9]*" title="只能為純數字字串" name="b_work" value="{b_work}"></div>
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
                <div class="check-row">
                    <input type="checkbox" name="boot_dbg" id="dbg" {is_dbg}>
                    <label for="dbg">啟用 Debug 模式</label>
                </div>
            </fieldset>
            <button type="submit">儲存並重啟設備</button>
        </form>
        <form action="/reset" method="POST" onsubmit="return confirm('確定要還原所有設定為預設值嗎？這將會清除當前設定並重啟設備。');">
            <button type="submit" style="background: #dc3545; margin-top: 15px;">還原預設設定</button>
        </form>
    </div>
</body>
</html>"""

    return html_template.format(
        ssid=conf["wifi"].get("ssid", ""),
        pwd=conf["wifi"].get("password", ""),
        srv_url=conf["server"].get("url", ""),
        p_learn=conf["pomodoro"].get("learning_t", 25),
        p_s_rest=conf["pomodoro"].get("short_rest_t", 5),
        p_l_rest=conf["pomodoro"].get("long_rest_t", 15),
        p_l_int=conf["pomodoro"].get("long_rest_interval", 4),
        p_target=conf["pomodoro"].get("target_count", 4),
        p_max_off=conf["pomodoro"].get("max_offline_records", 10),
        b_start=conf["pomodoro"].get("buzzer_start", "1350"),
        b_fin=conf["pomodoro"].get("buzzer_finish", "135565310"),
        b_s_rest=conf["pomodoro"].get("buzzer_short_rest", "530"),
        b_l_rest=conf["pomodoro"].get("buzzer_long_rest", "53530"),
        b_work=conf["pomodoro"].get("buzzer_work", "350"),
        s_pomo=s_pomo,
        s_cam=s_cam,
        s_oth=s_oth,
        is_dbg=is_dbg,
    )


# --- 4. Web Server 主迴圈 ---
def reboot(dm=None):
    if dm:
        dm.clear()
        dm.draw_text_centered("Rebooting...", 30)
        dm.commit()
    time.sleep(1)
    machine.reset()

def start_server(dm=None):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("", 80))
    s.listen(5)
    print("Web Server 啟動...")

    while True:
        try:
            conn, addr = s.accept()
            # 加上 Timeout 保護！避免瀏覽器「預先連線但不傳資料」或「傳送時丟包」導致的無限死鎖！
            conn.settimeout(2.0)
            
            request = b""
            try:
                request = conn.recv(2048).decode("utf-8", "ignore")
            except OSError:
                # 接收超時 (例如只是掃描端口)
                pass

            if not request:
                conn.close()
                continue

            # 將傳送的 Timeout 放寬到 10 秒，避免手機網路傳輸慢時被 ESP32 強制切斷！
            conn.settimeout(10.0)
            
            # 印出這行，你就能在後端看到手機到底請求了什麼網址！
            print(f">>> 收到請求: {request.split(chr(10))[0]}")

            if request.startswith("POST /setting"):
                parts = request.split("\r\n\r\n")
                if len(parts) > 1:
                    body = parts[1]
                    raw_params = {
                        pair.split("=")[0]: pair.split("=")[1]
                        for pair in body.split("&")
                        if "=" in pair
                    }
                    decoded_params = {k: url_decode(v) for k, v in raw_params.items()}

                    if save_config(decoded_params):
                        response = "HTTP/1.1 200 OK\nContent-Type: text/html; charset=utf-8\n\n"
                        response += "<h2>設定成功！</h2><p>系統重啟中...</p>"
                        conn.send(response)
                        conn.close()
                        reboot(dm)
            elif request.startswith("POST /reset"):
                try:
                    with open("base.json", "r") as f_base:
                        base_data = f_base.read()
                    with open(CONFIG_FILE, "w") as f_conf:
                        f_conf.write(base_data)
                    response = "HTTP/1.1 200 OK\nContent-Type: text/html; charset=utf-8\n\n"
                    response += "<h2>重置成功！</h2><p>設定已還原為預設值，系統重啟中...</p>"
                    conn.send(response)
                    conn.close()
                    reboot(dm)
                except Exception as e:
                    print("Reset config error:", e)
                    response = "HTTP/1.1 500 OK\nContent-Type: text/html; charset=utf-8\n\n"
                    response += "<h2>重置失敗！</h2><p>發生錯誤，請稍後再試。</p>"
                    conn.send(response)
                    conn.close()
            elif request.startswith("GET /setting"):
                import gc; gc.collect()
                conn.send("HTTP/1.1 200 OK\nContent-Type: text/html; charset=utf-8\n\n")
                conn.send(get_html())
            else:
                # Captive Portal / 未知網址重定向
                ip = network.WLAN(network.AP_IF).ifconfig()[0]
                conn.send(f"HTTP/1.1 302 Found\nLocation: http://{ip}/setting\n\n")

            conn.close()
        except OSError as e:
            # send 或處理過程的超時
            print(f"Socket 超時或斷線: {e}")
            try:
                conn.close()
            except Exception:
                pass
        except Exception as e:
            print("Request Error:", e)
            try:
                conn.close()
            except Exception:
                pass


# --- 5. 啟動 AP ---
def run():
    print("[Standalone Web] Starting...")
    
    # 預先刪除 Flag，確保萬一手邊沒手機設定，或是手動重啟時，系統可以回復正常 App！
    try:
        os.remove("web_config.flag")
    except Exception:
        pass

    dm = None
    try:
        from lib.display_manager import DisplayManager
        from lib.ssd1306 import SSD1306_I2C
        i2c = machine.I2C(0, scl=machine.Pin(22), sda=machine.Pin(21), freq=400000)
        display = SSD1306_I2C(128, 64, i2c)
        dm = DisplayManager(display)
        dm.clear()
        dm.draw_header_centered("Web Config")
        dm.draw_text_centered("Loading AP...", 36)
        dm.commit()
    except Exception as e:
        print("Display Init Error:", e)

    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    ap.config(essid="Pomodoro🍅")
    
    for _ in range(30):
        if ap.active():
            break
        time.sleep(0.1)

    ip = ap.ifconfig()[0]
    print("AP started. IP:", ip)

    if dm:
        dm.clear()
        dm.draw_header_centered("Web Config")
        dm.draw_text_centered(f"{ip}", 30)
        dm.draw_text_centered("Connect AP", 45)
        dm.commit()
        
    start_server(dm)

if __name__ == '__main__':
    run()
