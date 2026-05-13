import json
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

        p = current_config["pomodoro"]
        p["learning_t"] = int(new_data.get("p_learn", 25))
        p["short_rest_t"] = int(new_data.get("p_s_rest", 5))
        p["long_rest_t"] = int(new_data.get("p_l_rest", 15))
        p["long_rest_interval"] = int(new_data.get("p_l_int", 4))
        p["target_count"] = int(new_data.get("p_target", 4))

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
        <form action="/" method="POST">
            <fieldset>
                <legend>網路與伺服器</legend>
                <div class="row"><label>WiFi SSID</label><input type="text" name="ssid" value="{ssid}"></div>
                <div class="row"><label>WiFi 密碼</label><input type="password" name="pwd" value="{pwd}"></div>
                <div class="row"><label>Server URL</label><input type="text" name="srv_url" value="{srv_url}"></div>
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

    return html_template.format(
        ssid=conf["wifi"]["ssid"],
        pwd=conf["wifi"]["password"],
        srv_url=conf["server"]["url"],
        p_learn=conf["pomodoro"]["learning_t"],
        p_s_rest=conf["pomodoro"]["short_rest_t"],
        s_pomo=s_pomo,
        s_cam=s_cam,
        s_oth=s_oth,
        is_dbg=is_dbg,
    )


# --- 4. Web Server 主迴圈 ---
def start_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("", 80))
    s.listen(5)
    print("Web Server 啟動...")

    while True:
        try:
            conn, addr = s.accept()
            request = conn.recv(2048).decode("utf-8")

            if "POST /" in request:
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
                        time.sleep(2)
                        machine.reset()
            else:
                response = "HTTP/1.1 200 OK\nContent-Type: text/html; charset=utf-8\n\n"
                response += get_html()
                conn.send(response)

            conn.close()
        except Exception as e:
            print("Request Error:", e)
            try:
                conn.close()
            except:
                pass


# --- 5. 啟動 AP ---
def setup_ap():
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    ap.config(essid="Pomodoro🍅")
    # print("請連線至 WiFi: ESP32-Smart-Config")
    print("打開網址: http://" + ap.ifconfig()[0])


# if __name__ == '__main__':
setup_ap()
start_server()
