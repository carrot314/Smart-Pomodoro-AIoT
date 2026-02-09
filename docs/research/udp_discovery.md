# 技術選型留檔：基於 UDP 廣播的服務自動發現方案 (MicroPython & Python)

## 1. 方案背景

針對 IoT 設備（ESP32/ESP8266）不支持 mDNS 且局域網內 IP 位址不固定的場景，通過樹莓派主動發送 UDP 廣播，讓 ESP 設備動態獲取中心節點 IP。

## 2. 系統架構

- **服務端 (Server)**: 樹莓派 5 (Python 3)
- 任務：獲取自身內網 IP，定期向 `255.255.255.255` 發送識別封包。

- **客戶端 (Client)**: ESP32/ESP8266 (MicroPython)
- 任務：啟動後監聽指定端口，解析封包獲取伺服器 IP，隨後進入業務邏輯。

---

## 3. 服務端實作：樹莓派 (Python)

```python
import socket
import time

def get_host_ip():
    """獲取樹莓派當前的內網 IP"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # 連接一個外部地址僅為了觸發獲取本地 IP，不會真正發送數據
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

def start_broadcast(port=5005, secret_key="PI_SERVICE"):
    """
    啟動 UDP 廣播
    :param port: 廣播端口
    :param secret_key: 用於驗證的身份標籤
    """
    server_ip = get_host_ip()
    # 配置 UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    # 封包內容格式: "標籤:IP"
    message = f"{secret_key}:{server_ip}".encode()

    print(f"[*] 樹莓派服務端已啟動, 當前 IP: {server_ip}")
    print(f"[*] 正在端口 {port} 發送廣播...")

    try:
        while True:
            sock.sendto(message, ("255.255.255.255", port))
            time.sleep(5)  # 每 5 秒發送一次
    except KeyboardInterrupt:
        print("\n[!] 廣播已停止")
    finally:
        sock.close()

if __name__ == "__main__":
    start_broadcast()

```

---

## 4. 客戶端實作：ESP 設備 (MicroPython)

```python
import socket
import network
import time

def find_server(port=5005, secret_key="PI_SERVICE"):
    """
    監聽廣播並獲取伺服器 IP
    :param port: 需與服務端一致
    :param secret_key: 用於驗證的標籤
    :return: 伺服器 IP 字串
    """
    # 1. 建立 UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # 允許地址重用，防止端口佔用報錯
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(('0.0.0.0', port))

    print("[*] 正在監聽局域網廣播...")

    while True:
        try:
            # 接收數據 (1024為緩衝區大小)
            data, addr = sock.recvfrom(1024)
            msg = data.decode()

            # 驗證數據格式
            if msg.startswith(secret_key):
                server_ip = msg.split(":")[1]
                print("[+] 成功獲取伺服器位置: ", server_ip)
                sock.close()
                return server_ip
        except Exception as e:
            print("[-] 接收失敗, 重試中...", e)
            time.sleep(1)

# -------------------------------------------------------
# 使用範例:
# -------------------------------------------------------
# wlan = network.WLAN(network.STA_IF)
# if wlan.isconnected():
#     target_ip = find_server()
#     # 此後可使用 target_ip 連接 MQTT (umqtt.simple) 或 HTTP (urequests)

```

---

## 5. 架構注意事項 (Memo)

1. **網絡環境**: UDP 廣播無法跨越子網（如不同網段的路由器），須確保設備在同一個局域網下。
2. **防火牆設定**: 在樹莓派上若有安裝 `ufw`，須開放 UDP 端口：

- `sudo ufw allow 5005/udp`

3. **封裝建議**:

- 在 MicroPython 中，建議將 `find_server()` 放在 `main.py` 的初始化階段。
- 獲取 IP 後可將其寫入本地文件，下次啟動先嘗試舊 IP，超時後再重新進入廣播監聽模式，以節省電力。

4. **擴展性**:

- 若未來有多台伺服器，可將 `secret_key` 改為 JSON 格式，包含更多設備資訊。
