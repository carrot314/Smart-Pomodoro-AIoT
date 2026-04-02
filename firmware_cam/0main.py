import binascii
import socket
import time

import machine
import ujson
import urequests
from libs.wlan_manager import (
    WLANManager,
)  # 假設你的 WLANManager 存在 libs/wlan_manager.py

CONFIG_PATH = "config.json"


def save_config(config_path, config_data):
    """將取得的 Key 寫回 config.json 永久保存"""
    try:
        with open(config_path, "w") as f:
            ujson.dump(config_data, f)
        print("設定檔已更新並儲存 (Key 寫入成功)。")
    except Exception as e:
        print(f"儲存設定檔失敗: {e}")


def register_device(net, config_path):
    """
    註冊流程：發送 UDP 廣播 -> 透過 HTTP GET 向伺服器輪詢拿 Key
    注意：這裡直接傳入 net 物件，以使用它內部最新的 config 和 IP/Port
    """
    chip_id = binascii.hexlify(machine.unique_id()).decode()
    net.config["info"]["id"] = chip_id

    # 準備 UDP 廣播訊息
    msg = ujson.dumps(net.config["info"])

    # 建立 UDP socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    # 從 WLANManager 取得目前最新的 IP 與 Port
    server_ip = net.config["server"].get("url", "")
    server_port = net.config["server"].get("port", 8000)

    # 清理 IP 格式 (防呆)
    # clean_ip = server_ip.replace("http://", "").replace("https://", "").strip("/")

    print("\n--- 進入設備註冊流程 ---")
    print(f"設備 ID: {chip_id}")
    print(f"目標伺服器: {server_ip}:{server_port}")

    while True:
        # 1. 發送 UDP 廣播 (通知伺服器 "我需要被註冊")
        try:
            # 這裡發送到你的 UDP 接收 Port (假設後端聽 50005)
            s.sendto(msg.encode("utf-8"), ("255.255.255.255", 50005))
            print("發送註冊報到廣播 (UDP)...")
        except Exception as e:
            print(f"UDP 發送失敗: {e}")

        # 2. 透過 HTTP GET 向 Django 查詢 Key 是否已核發
        api_url = f"http://{server_ip}:{server_port}/devices/check_key/{chip_id}/"

        try:
            print("查詢註冊狀態...")
            res = urequests.get(api_url)

            if res.status_code == 200:
                data = res.json()

                # 如果後端回傳 success 並附帶 key，代表前端已審核通過
                if data.get("status") == "success" and data.get("key"):
                    new_key = data.get("key")
                    print(f"🎉 註冊成功！取得 Key: {new_key}")

                    # 更新 net.config 並寫入檔案
                    net.config["info"]["key"] = new_key
                    save_config(config_path, net.config)

                    res.close()
                    break  # 成功拿到 Key，打破迴圈離開！
                else:
                    print("等待前端審核中...")
            else:
                print(f"伺服器無效回應 (HTTP {res.status_code})")

            res.close()
        except Exception as e:
            print(f"HTTP 請求失敗 (伺服器可能正在重啟): {e}")

        # 3. 休息 3 秒再問一次，避免塞爆網路
        time.sleep(3)

    s.close()
    print("--- 註冊流程結束 ---\n")


def main():
    net = WLANManager(CONFIG_PATH)

    if not net.connect():
        print("Wi-Fi 連線失敗，程式停止。")
        return

    while True:
        # 完美沿用你的 test_server()，什麼參數都不用加！
        if net.test_server():

            key = net.config["info"].get("key", "")

            if key != "":
                print(f"✅ 設備已註冊，Key: {key}")
                print(">>> 執行正式業務邏輯 <<<")
                time.sleep(5)
                break
            else:
                print("⚠️ 找不到 Key，進入註冊流程...")
                register_device(net, CONFIG_PATH)

        else:
            print("伺服器斷線，開啟 UDP 監聽尋找新廣播...")
            if net.capture_broadcast_ip(port=50000, timeout=15):
                print("已更新伺服器 IP，重試連線...")
                continue
            else:
                time.sleep(5)


if __name__ == "__main__":
    main()
