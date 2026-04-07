import gc
import sys

import machine
import uasyncio as asyncio
import ubinascii  # 用於轉換十六進制
import ujson
import uos  # 用於生成隨機亂數

# 引入你的相機模組
from camera import Camera, FrameSize, PixelFormat
from libs.async_websocket_client import AsyncWebsocketClient
from libs.wlan_manager import WLANManager

# 設備專屬身份驗證
DEVICE_ID = "d4e9f4a09f1c"
DEVICE_KEY = "cb456d0b82ea94ef9e7a15a84b1e81847c12fccf46a8eaf2c14189c4e9567e94"

ws_client = AsyncWebsocketClient(ms_delay_for_read=50)
current_pomodoro_id = None
cam = Camera()

# --- 串流專用設定 ---
# 生成 8 碼隨機 Hex 字串作為安全路徑，例如: "/7f8b9a2c"
STREAM_PATH = ubinascii.hexlify(uos.urandom(4)).decode()
STREAM_PORT = 80
STREAM_DELAY_MS = 10 # 將根據設定檔動態調整


async def mjpeg_handler(reader, writer):
    """處理前端瀏覽器直接連過來的 HTTP 請求，並連續推播 JPEG"""
    try:
        req = await reader.readline()
        if not req:
            await writer.aclose()
            return
        
        req_str = req.decode('utf-8').strip()
        
        # 安全防護：只回應我們生成的隨機路徑
        if STREAM_PATH not in req_str:
            writer.write(b"HTTP/1.1 404 Not Found\r\n\r\n")
            await writer.drain()
            await writer.aclose()
            return

        print("[MJPEG] 接受連線！開始推送最高效能視訊流...")
        
        # 發送 MJPEG 專用 HTTP 標頭
        writer.write(b"HTTP/1.1 200 OK\r\n")
        writer.write(b"Content-Type: multipart/x-mixed-replace; boundary=frame\r\n")
        writer.write(b"Connection: close\r\n\r\n")
        await writer.drain()

        # 核心迴圈：不斷拍照並塞入 TCP 緩衝區
        while True:
            raw_img = cam.capture()
            if raw_img:
                img_bytes = bytes(raw_img)
                
                # 寫入單張影格的邊界與標頭
                writer.write(b"--frame\r\n")
                writer.write(b"Content-Type: image/jpeg\r\n")
                writer.write(f"Content-Length: {len(img_bytes)}\r\n\r\n".encode())
                await writer.drain()
                
                # 寫入二進制圖片
                writer.write(img_bytes)
                writer.write(b"\r\n")
                await writer.drain()
                
            await asyncio.sleep_ms(STREAM_DELAY_MS)
            gc.collect()

    except OSError:
        # 當前端關閉網頁 (連線中斷) 時會觸發 OSError (通常是 104 或 32)
        print("[MJPEG] 串流結束 (前端關閉或離開網頁)")
    except Exception as e:
        print("[MJPEG] 未知例外:")
        sys.print_exception(e)
    finally:
        await writer.aclose()


async def mjpeg_server_setup(net):
    """負責讀取設定、初始化相機並啟動 MJPEG 伺服器的背景任務"""
    global STREAM_DELAY_MS
    
    cam_config = net.config.get("camera", {})
    # 因為跳過了 WS 的 Masking 運算，這裡大膽開到 VGA 甚至 SVGA 都沒問題！
    framesize_str = cam_config.get("framesize", "VGA")
    fb_count = cam_config.get("fb_count", 2)
    target_fps = cam_config.get("fps", 10)
    
    STREAM_DELAY_MS = int(1000 / target_fps) if target_fps > 0 else 100
    
    try:
        f_value = getattr(FrameSize, framesize_str)
        cam.reconfigure(frame_size=f_value, fb_count=fb_count, pixel_format=PixelFormat.JPEG)
        print(f"[相機] 準備就緒 -> 解析度: {framesize_str}, 安全路徑: {STREAM_PATH}")
    except Exception as e:
        print(f"[相機] 初始化失敗: {e}")
        return

    # 啟動非同步 HTTP 伺服器，綁定本機 IP 與 Port 81
    server = await asyncio.start_server(mjpeg_handler, "0.0.0.0", STREAM_PORT)
    print(f"[系統] MJPEG 伺服器已啟動於 Port {STREAM_PORT}")
    
    # 讓伺服器任務常駐於事件迴圈
    while True:
        await asyncio.sleep(3600)


async def connection_manager(net):
    """負責管理 Wi-Fi 與 WebSocket 連線"""
    while True:
        if not net.wlan.isconnected():
            print("[網路] Wi-Fi 斷線，嘗試重新連線...")
            net.connect()
            await asyncio.sleep(3)
            continue
            
        # 獲取本機 IP，用於組裝串流網址
        local_ip = net.wlan.ifconfig()[0]

        is_open = await ws_client.open()
        if not is_open:
            print("\n[系統] WebSocket 未連線，開始尋找伺服器...")
            server_alive = net.test_server()
            if not server_alive:
                net.capture_broadcast_ip()
            
            ip = net.config["server"].get("url", "")
            port = net.config["server"].get("port", 8000)
            
            if ip:
                clean_ip = ip.replace("http://", "").replace("https://", "").strip("/")
                url = f"ws://{clean_ip}:{port}/devices/ws/status/{DEVICE_ID}/?key={DEVICE_KEY}"
                custom_headers = [(b"Authorization", f"Bearer {DEVICE_KEY}".encode())]
                
                try:
                    success = await ws_client.handshake(url, headers=custom_headers)
                    if success:
                        print("[系統] WebSocket 握手成功！")
                        
                        # --- 【核心修改】握手成功後，立刻把生成的 MJPEG 隨機網址告訴 Django ---
                        stream_url = f"http://{local_ip}:{STREAM_PORT}/{STREAM_PATH}"
                        msg = ujson.dumps({
                            "type": "stream_info", 
                            "ip": local_ip,
                            "port": STREAM_PORT,
                            "path": STREAM_PATH
                        })
                        await ws_client.send(msg)
                        print(f"[通訊] 已將安全串流網址發送至伺服器: {stream_url}")
                        
                except Exception as e:
                    print(f"[系統] WebSocket 連線異常: {e}")
            else:
                print("[系統] 尚未獲得有效的伺服器 IP，稍後重試。")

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
    await asyncio.gather(
        connection_manager(net),
        receiver_task(),
        heartbeat_task(),
        mjpeg_server_setup(net)  # <--- 換成全新的 MJPEG 伺服器任務
    )

# if __name__ == "__main__":
asyncio.run(main())