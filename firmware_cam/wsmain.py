import gc
import sys

import machine
import uasyncio as asyncio
import ujson

# 引入你的相機模組
from camera import Camera, FrameSize, PixelFormat
from libs.async_websocket_client import AsyncWebsocketClient
from libs.wlan_manager import WLANManager

# 設備專屬身份驗證
DEVICE_ID = "a0b7652c9738"
DEVICE_KEY = "3899ee92cb285147bbe116ce15adcb9e6814aeb89659c785561eb51b3142f862"

ws_client = AsyncWebsocketClient(ms_delay_for_read=50)
current_pomodoro_id = None

# 全域相機物件
cam = Camera()

async def connection_manager(net):
    """負責管理 Wi-Fi、動態獲取伺服器 IP 與 WebSocket 連線"""
    while True:
        # 1. 確保 Wi-Fi 連線
        if not net.wlan.isconnected():
            print("[網路] Wi-Fi 斷線，嘗試重新連線...")
            net.connect()
            await asyncio.sleep(3)
            continue # 如果還是連不上，等下一輪再試

        # 2. 檢查 WebSocket 狀態
        is_open = await ws_client.open()
        
        if not is_open:
            print("\n[系統] WebSocket 未連線，開始尋找伺服器...")
            
            # --- 核心邏輯：動態尋找與更新 IP ---
            
            # A. 先測試當前設定檔內的 IP 是否活著
            # (因為 WLANManager 的 urequests 會阻塞，斷線時阻塞幾秒是可接受的)
            server_alive = net.test_server()
            
            # B. 如果 HTTP 不通，啟動 UDP 監聽抓取新廣播
            if not server_alive:
                print("[系統] HTTP 測試失敗，啟動 UDP 監聽尋找新廣播 IP...")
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
                
                print(f"[系統] 準備發起 WS 握手: {url}")
                try:
                    # 傳入 URL 與自訂 Headers 進行連線
                    success = await ws_client.handshake(url, headers=custom_headers)
                    if success:
                        print("[系統] WebSocket 握手成功！")
                except Exception as e:
                    print(f"[系統] WebSocket 連線異常: {e}")
            else:
                print("[系統] 尚未獲得有效的伺服器 IP，稍後重試。")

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
                        print(f"[接收] 伺服器時間同步: {data['datetime']}")
                        machine.RTC().datetime(tuple(data["datetime"]))
                        
                    elif msg_type == "pong":
                        print("[接收] 收到 Pong (心跳正常)")
                        
                    elif msg_type == "pomodoro_started_ack":
                        current_pomodoro_id = data.get("pomodoro_id")
                        print(f"[接收] 番茄鐘建立成功！ID: {current_pomodoro_id}")
                        
                    elif msg_type == "pomodoro_updated_ack":
                        print("[接收] 番茄鐘狀態更新成功！")
                        
                except Exception as e:
                    print(f"[接收] 訊息處理失敗: {e}, 內容: {msg}")
        else:
            await asyncio.sleep(1)


async def heartbeat_task():
    """定時發送 Ping 心跳包維持連線"""
    while True:
        is_open = await ws_client.open()
        if is_open:
            ping_msg = ujson.dumps({"type": "ping"})
            await ws_client.send(ping_msg)
            print("[發送] Ping...")
        
        await asyncio.sleep(20) # 每 20 秒發送一次心跳

async def video_stream_task(net):
    """負責讀取設定、初始化相機並發送視訊流的任務"""
    
    cam_config = net.config.get("camera", {})
    framesize_str = cam_config.get("framesize", "QVGA")
    fb_count = cam_config.get("fb_count", 2)
    target_fps = cam_config.get("fps", 10)
    
    delay_ms = int(1000 / target_fps) if target_fps > 0 else 100
    
    try:
        f_value = getattr(FrameSize, framesize_str)
        cam.reconfigure(
            frame_size=f_value, 
            fb_count=fb_count, 
            pixel_format=PixelFormat.JPEG
        )
        print(f"[相機] 初始化成功 -> 解析度: {framesize_str}, 緩衝區: {fb_count}, 目標FPS: {target_fps}")
    except Exception as e:
        print(f"[相機] 初始化失敗或不支援該解析度: {e}")
        return

    while True:
        is_open = await ws_client.open()
        
        if is_open:
            try:
                # 1. 擷取影像 (此時拿到的是 memoryview 或是 bytearray)
                raw_img = cam.capture()
                
                if raw_img:
                    # 2. 強制將資料轉換為純 bytes，迎合 ws.py 的嚴格型態檢查！
                    img_bytes = bytes(raw_img)
                    
                    # 3. 發送純 bytes
                    await ws_client.send(img_bytes)
                    
                    # 4. 【加回來的提示】印出成功發送與檔案大小，方便監控網路狀態
                    print(f"[視訊流] 成功發送影像，大小: {len(img_bytes)} bytes")
                    
            except Exception as e:
                print("[發送] 影像傳輸異常:")
                # 印出完整的錯誤追蹤，找出真正的當機原因
                sys.print_exception(e)
            
            await asyncio.sleep_ms(delay_ms)
        else:
            await asyncio.sleep(1)
            
        gc.collect()

async def main():
    net = WLANManager()
    
    print("啟動系統核心任務...")
    # 將視訊任務排入事件迴圈，並把 net 傳進去以讀取設定
    await asyncio.gather(
        connection_manager(net),
        receiver_task(),
        heartbeat_task(),
        video_stream_task(net)
    )

# if __name__ == "__main__":
asyncio.run(main())