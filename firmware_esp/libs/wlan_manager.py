import socket  # 為了接收 UDP 廣播新增
import time

import network
import ujson
import urequests


class WLANManager:
    def __init__(self, config_path="config.json"):
        self.config_path = config_path
        self.wlan = network.WLAN(network.STA_IF)
        self.wlan.active(True)
        self.config = self._load_config()

    def _load_config(self):
        try:
            with open(self.config_path) as f:
                return ujson.load(f)
        except Exception as e:
            print(f"config.json not found: {e}")
            return None

    def connect(self):
        if not self.config:
            return False

        ssid = self.config["wifi"]["ssid"]
        pw = self.config["wifi"]["password"]
        # 核心修正：強制清空軟重啟殘留的「假連線」狀態
        self.wlan.disconnect()
        time.sleep(0.5)  # 給硬體 0.5 秒的時間釋放資源

        # if not self.wlan.isconnected():
        print(f"Connecting to {ssid}:{pw}...")
        self.wlan.connect(ssid, pw)

        # 等待連線，最多等 10 秒
        attempt = 0
        while not self.wlan.isconnected() and attempt < 10:
            time.sleep(1)
            attempt += 1
            print(".", end="")

        if self.wlan.isconnected():
            print(f"\nConnected! IP address: {self.wlan.ifconfig()[0]}")
            return True
        else:
            print("\nConnection failed")
            return False

    def test_server(self, endpoint=""):
        """測試伺服器是否在線"""
        if not self.wlan.isconnected():
            return False

        # 讀取 IP 與 Port (使用 get 預設防呆，若 json 沒寫 port 預設為 8000)
        ip = self.config["server"].get("url", "")
        port = self.config["server"].get("port", 8000)
        timeout = self.config["server"].get("timeout", 5)
        
        # 濾掉可能手動輸入的 http://，確保組合時格式正確
        clean_ip = ip.replace("http://", "").replace("https://", "").strip("/")
        
        # 組合包含通訊埠的完整網址 (例如 http://192.168.1.100:8000/)
        full_url = f"http://{clean_ip}:{port}/{endpoint}"
        
        try:
            print(f"Testing server: {full_url}")
            response = urequests.get(full_url, timeout=timeout)
            status = response.status_code
            response.close() # 務必關閉連線釋放記憶體
            
            # 【重要細節】
            # Django 在沒有設定根目錄 '/' 的路由時，預設會回傳 404 Not Found。
            # 但只要伺服器有「回傳狀態碼」(不管是 200 還是 404)，就代表 Socket 有通、伺服器活著。
            if status == 200 or status == 404:
                print(f"Server is online (HTTP {status})")
                return True
            else:
                print(f"Server returned abnormal status code: {status}")
                
        except Exception as e:
            print(f"Server connection abnormal (possibly not started or firewall blocking): {e}")
        
        return False

    # ==========================================
    #  UDP 廣播接收與設定檔更新功能
    # ==========================================

    def capture_broadcast_ip(self, port=50000, timeout=15):
        """開啟 UDP 監聽抓取廣播源 IP，並解析 Payload 更新設定"""
        if not self.wlan.isconnected():
            return False

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(("", port))
            sock.settimeout(timeout)
            print(f"Listening for server broadcast (Port {port})...")
            
            # 接收封包
            data, addr = sock.recvfrom(1024)
            server_ip = addr[0]
            print(f"Received broadcast! Source IP: {server_ip}")
            
            # 解析廣播 JSON 內容
            try:
                payload = ujson.loads(data.decode("utf-8"))
                # 如果廣播裡有 port 就抓取，沒有的話預設為 8000
                server_port = payload.get("port", 8000) 
            except Exception as e:
                print(f"Broadcast content parsing failed (not JSON format): {e}")
                # 解析失敗的話，維持使用設定檔裡原有的 port
                server_port = self.config["server"].get("port", 8000)

            # 內部自動調用更新函數
            self._update_server_config(server_ip, server_port)
            return True  # 成功抓到並處理完畢

        except Exception as e:
            print(f"Failed to receive broadcast (timeout or error): {e}")
            return False
        finally:
            sock.close()

    def _update_server_config(self, new_ip, new_port):
        """更新並保存新的 IP 與 Port"""
        if not self.config:
            return

        current_ip = self.config["server"].get("url")
        current_port = self.config["server"].get("port")

        # 只要 IP 或 Port 其中一個有變動，就執行寫入
        if current_ip != new_ip or current_port != new_port:
            self.config["server"]["url"] = new_ip
            self.config["server"]["port"] = new_port
            try:
                with open(self.config_path, "w") as f:
                    ujson.dump(self.config, f)
                print(f"Configuration updated -> IP: {new_ip}, Port: {new_port}")
            except Exception as e:
                print(f"Failed to write configuration file: {e}")
        else:
            print("Server IP and Port have not changed, no need to update configuration file.")