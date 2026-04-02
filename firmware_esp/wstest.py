
import machine
import uasyncio as asyncio
import ujson
from libs.async_websocket_client import AsyncWebsocketClient
from libs.wlan_manager import WLANManager

# 設備專屬身份驗證
DEVICE_ID = "a0b7652c9738"
DEVICE_KEY = "3899ee92cb285147bbe116ce15adcb9e6814aeb89659c785561eb51b3142f862"

ws_client = AsyncWebsocketClient(ms_delay_for_read=50)
current_pomodoro_id = None

async def connection_manager(net):
    """負責管理 Wi-Fi、動態獲取伺服器 IP 與 WebSocket 連線"""
    while True:
        # 1. 確保 Wi-Fi 連線
        if not net.wlan.isconnected():
            print("[NET] Wi-Fi disconnected, retrying...")
            net.connect()
            await asyncio.sleep(3)
            continue # 如果還是連不上，等下一輪再試

        # 2. 檢查 WebSocket 狀態
        is_open = await ws_client.open()
        
        if not is_open:
            print("\n[SYS] WebSocket not connected, searching server...")
            
            # --- 核心邏輯：動態尋找與更新 IP ---
            
            # A. 先測試當前設定檔內的 IP 是否活著
            # (因為 WLANManager 的 urequests 會阻塞，斷線時阻塞幾秒是可接受的)
            server_alive = net.test_server()
            
            # B. 如果 HTTP 不通，啟動 UDP 監聽抓取新廣播
            if not server_alive:
                print("[SYS] HTTP test failed, starting UDP listening to find new broadcast IP...")
                # 這裡會卡住等待廣播 (由 WLANManager 內的 timeout 控制)
                net.capture_broadcast_ip()
            
            # C. 重新讀取 (可能剛被更新的) IP 與 Port
            ip = net.config["server"].get("url", "")
            port = net.config["server"].get("port", 8000)
            
            if ip:
                clean_ip = ip.replace("http://", "").replace("https://", "").strip("/")
                
                # 組合 WebSocket URL (加入 Key 作為 Query String 供 Django 驗證)
                url = f"ws://{clean_ip}:{port}/devices/ws/status/{DEVICE_ID}/?key={DEVICE_KEY}"
                
                # 準備握手 Headers (第二層防護：將 Key 也放入 Header，看你 Django 喜歡抓哪種)
                custom_headers = [
                    (b"Authorization", f"Bearer {DEVICE_KEY}".encode())
                ]
                
                print(f"[SYS] Preparing WS handshake: {url}")
                try:
                    # 傳入 URL 與自訂 Headers 進行連線
                    success = await ws_client.handshake(url, headers=custom_headers)
                    if success:
                        print("[SYS] WebSocket handshake successful!")
                except Exception as e:
                    print(f"[SYS] WebSocket connection error: {e}")
            else:
                print("[SYS] No valid server IP obtained, retrying...")

        # 每次檢查間隔 5 秒
        await asyncio.sleep(5)


async def receiver_task():
    """專門負責接收並解析 Django 訊息的任務"""
    global current_pomodoro_id
    
    while True:
        is_open = await ws_client.open()
        if is_open:
            # 這裡會等待直到伺服器傳訊息過來 (PING/PONG 在 ws.py 底層已自動處理)
            msg = await ws_client.recv()
            if msg:
                try:
                    data = ujson.loads(msg)
                    msg_type = data.get("type")
                    status = data.get("status")
                    
                    if status == "alive" and "datetime" in data:
                        print(f"[RECV] Server time sync: {data['datetime']}")
                        machine.RTC().datetime(tuple(data["datetime"]))
                        
                    elif msg_type == "pong":
                        print("[RECV] Received Pong (heartbeat normal)")
                        
                    elif msg_type == "pomodoro_started_ack":
                        current_pomodoro_id = data.get("pomodoro_id")
                        print(f"[RECV] Pomodoro created successfully! ID: {current_pomodoro_id}")
                        
                    elif msg_type == "pomodoro_updated_ack":
                        print("[RECV] Pomodoro status updated successfully!")
                        
                except Exception as e:
                    print(f"[RECV] Message processing failed: {e}, Content: {msg}")
        else:
            await asyncio.sleep(1)


async def heartbeat_task():
    """定時發送 Ping 心跳包維持連線"""
    while True:
        is_open = await ws_client.open()
        if is_open:
            ping_msg = ujson.dumps({"type": "ping"})
            await ws_client.send(ping_msg)
            print("[SEND] Ping...")
        
        await asyncio.sleep(20) # 每 20 秒發送一次心跳


async def main():
    net = WLANManager()
    
    print("[SYS] Starting system core tasks...")
    # 將所有任務排入事件迴圈
    await asyncio.gather(
        connection_manager(net),
        receiver_task(),
        heartbeat_task()
    )

# if __name__ == "__main__":
asyncio.run(main())