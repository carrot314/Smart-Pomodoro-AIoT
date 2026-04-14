import asyncio
import json
import socket

from channels.generic.websocket import AsyncWebsocketConsumer


class DevicePairingConsumer(AsyncWebsocketConsumer):
    """設備配對 WebSocket 消費者
    
    負責處理來自網頁端的 WebSocket 連線，並在背景啟動 UDP 監聽，
    以接收來自 ESP32 的廣播封包，然後將設備資訊轉發給網頁端。
    """

    # TODO: 異步監聽配對設備的 UDP 通訊埠，將來需將此規範化為配置文件
    LISTEN_PORT: int = 50005

    BUFFER_SIZE: int = 1024

    async def connect(self) -> None:
        """處理 WebSocket 連線建立

        接受連線，並在背景啟動 UDP 監聽任務，以尋找附近進行配對的設備。
        """
        await self.accept()
        print("DEBUG: 網頁已連線，準備開啟 UDP 監聽...")
        
        # 🔥 核心魔法：啟動一個背景任務去聽 UDP，綁定在這個 WebSocket 上
        self.udp_listen_task = asyncio.create_task(self.listen_for_udp())

    async def disconnect(self, code: int) -> None:
        """處理 WebSocket 連線關閉

        當網頁端關閉連線時，安全的取消 UDP 監聽任務，並釋放資源。
        
        Args:
            code (int): 關閉代碼。
        """
        print("DEBUG: 網頁關閉，停止 UDP 監聽...")
        
        # 網頁一關，立刻「砍掉」這個 UDP 監聽任務，釋放 50000 端口
        if hasattr(self, 'udp_listen_task'):
            self.udp_listen_task.cancel()

    async def listen_for_udp(self) -> None:
        """在背景監聽 UDP 廣播封包的異步方法

        設定非阻塞 Socket 等待 ESP32 或者週邊設備的廣播，
        接收到正確的 JSON 後會轉發至前端網頁 WebSocket。

        Raises:
            Exception: 如果 UDP 監聽過程中遭遇不可預期的錯誤。
        """
        # 取得 Django Channels 當前的事件循環
        loop = asyncio.get_running_loop()
        
        # 建立 UDP Socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # 允許地址重用，避免端口卡死
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("", self.LISTEN_PORT))
        
        # 🔥 這是最關鍵的一行：讓 Socket 變成非阻塞！
        # 這樣它就不會卡死 Django 的其他進程了
        sock.setblocking(False) 

        try:
            while True:
                # 使用異步方式等待封包 (需要 Python 3.11+ 支援，樹莓派新系統都有)
                data, addr = await loop.sock_recvfrom(sock, self.BUFFER_SIZE)
                
                message = data.decode("utf-8")
                try:
                    payload = json.loads(message)
                    print(f"抓到設備！IP: {addr[0]}, 內容: {payload}")
                    payload["ip"] = addr[0]
                    # 既然都在同一個類別裡，直接丟給前端網頁，不用透過什麼群組或郵局了！
                    await self.send(text_data=json.dumps(payload))
                    
                except json.JSONDecodeError:
                    print("收到的廣播不是合法的 JSON 格式")
                    
        except asyncio.CancelledError:
            # 當 self.udp_listen_task.cancel() 被呼叫時，會觸發這裡
            sock.close()
            print("DEBUG: UDP Socket 已安全關閉並釋放")
        except Exception as e:
            print(f"UDP 監聽發生未預期錯誤: {e}")
            sock.close()