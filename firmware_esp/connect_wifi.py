
import network
import time
import json
import socket


# ── 從設定檔讀取網路設定 ──────────────────────────────────────
def load_config(path='network_config.json'):
    try:
        with open(path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"[ERROR] 讀取設定檔失敗: {e}")
        return None


# ── Wi-Fi 連線 ───────────────────────────────────────────────
def connect_wifi(ssid, password, timeout=15):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if wlan.isconnected():
        print(f"[WiFi] 已經連線，IP: {wlan.ifconfig()[0]}")
        return wlan

    print(f"[WiFi] 正在連接 {ssid} ...")
    wlan.connect(ssid, password)

    for remaining in range(timeout, 0, -1):
        if wlan.isconnected():
            print(f"[WiFi] 連線成功！IP: {wlan.ifconfig()[0]}")
            return wlan
        print(f"[WiFi] 等待中... 剩餘 {remaining}s")
        time.sleep(1)

    print("[WiFi] 連線超時失敗")
    return None


# ── TCP Ping（對 ESP32-CAM port 80）─────────────────────────
def tcp_ping(host, port=80, timeout=3):
    """
    嘗試對 ESP32-CAM 的 port 80 建立 TCP 連線來確認是否在線。
    回傳 True = 可達，False = 不可達
    """
    try:
        addr = socket.getaddrinfo(host, port)[0][-1]
        s = socket.socket()
        s.settimeout(timeout)
        s.connect(addr)
        s.close()
        print(f"[PING] ESP32-CAM {host}:{port} ✓ 在線")
        return True
    except Exception as e:
        print(f"[PING] ESP32-CAM {host}:{port} ✗ 離線 ({e})")
        return False


# ── 帶重試的 ping ────────────────────────────────────────────
def ping_with_retry(host, port=80, retries=3, interval=2):
    """
    Wi-Fi 剛連上時路由尚未穩定，加重試機制避免誤判。
    """
    for i in range(retries):
        if tcp_ping(host, port):
            return True
        if i < retries - 1:
            print(f"[PING] 第 {i + 1} 次失敗，{interval}s 後重試...")
            time.sleep(interval)
    print(f"[PING] ESP32-CAM {host} — 全部 {retries} 次嘗試均失敗")
    return False


# ── 主程式 ───────────────────────────────────────────────────
def main():
    config = load_config()
    if config is None:
        return

    # 連接 Wi-Fi
    wlan = connect_wifi(config['WIFI_SSID'], config['WIFI_PASS'])
    if wlan is None:
        return

    # 讀取 CAM 位址（從設定檔取得，預設 port 80）
    cam_host = config.get('CAM_IP', '192.168.1.100')
    cam_port = config.get('CAM_PORT', 80)

    print(f"\n[主程式] 開始確認 ESP32-CAM ({cam_host}:{cam_port}) 是否在線...")
    if ping_with_retry(cam_host, cam_port, retries=3, interval=2):
        print("[主程式] ESP32-CAM 在線，可以開始串流或傳輸資料！")
        # TODO: 在這裡放後續邏輯（抓影像、傳資料等）
    else:
        print("[主程式] ESP32-CAM 不在線，請確認設備電源與網路。")


if __name__ == '__main__':
    main()