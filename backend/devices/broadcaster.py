import json
import socket
import time

# 設定廣播的目標 Port 和頻率
BROADCAST_PORT: int = 50000
BROADCAST_INTERVAL: int = 5  # 每 5 秒廣播一次

def get_local_ip() -> str:
    """獲取本機在區網中的 IP 地址

    透過建立對外的 UDP socket 連線來自動偵測出對外的 Local IP，
    若失敗則回傳 127.0.0.1。

    Returns:
        str: 偵測到的 IP 地址字串。
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # 連線到一個外部地址來獲取正確的區網 IP (不會真的送出封包)
        s.connect(('1.1.1.1', 1))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

def start_broadcasting() -> None:
    """啟動 UDP 廣播服務迴圈

    持續發送包含本機 IP 的 JSON 廣播封包以供外部設備識別與連線。
    每隔 `BROADCAST_INTERVAL` 執行一次，會在遭遇 KeyboardInterrupt 時退出。

    Raises:
        Exception: 廣播過程中若發生未預期錯誤，會被捕捉並印出然後重新嘗試。
    """
    # 建立 UDP Socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    
    # 允許廣播模式
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    
    # print("啟動 IoT 伺服器廣播服務...")
    
    while True:
        try:
            current_ip = get_local_ip()
            
            # 準備要廣播給邊緣設備的 JSON 資訊
            message = {
                "server_name": "RaspberryPi_IoT_Hub",
                "ip": current_ip,
            }
            
            # 將資料轉成 byte 並廣播到 255.255.255.255
            payload = json.dumps(message).encode('utf-8')
            sock.sendto(payload, ('<broadcast>', BROADCAST_PORT))
            
            # print(f"已廣播: {message}")
            time.sleep(BROADCAST_INTERVAL)
            
        except KeyboardInterrupt:
            # print("廣播服務停止。")
            break
        except Exception as e:
            print(f"廣播發生錯誤: {e}")
            time.sleep(5) # 發生錯誤時暫停一下再重試

if __name__ == '__main__':
    start_broadcasting()