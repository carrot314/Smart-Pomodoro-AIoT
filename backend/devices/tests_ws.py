import asyncio
import json
import socket

import websockets


async def test_pairing():
    # 測試環境地址，假設 Server 跑在 8080
    uri = "ws://127.0.0.1:8080/devices/ws/pairing/"
    print(f"🔗 正在連線至 {uri} ...")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket 連線成功！")
            
            # 準備模擬一個 ESP32 發出的 UDP 廣播
            mock_payload = {
                "chip_id": "test_esp32_001",
                "device_type": "pomodoro",
                "device_name": "測試裝置"
            }
            
            print("🚀 正在模擬發送 UDP 廣播到 127.0.0.1:50005 ...")
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            # 發送到本地 50005 端口，這是 Consumer 監聽的地方
            sock.sendto(json.dumps(mock_payload).encode(), ("127.0.0.1", 50005))
            sock.close()

            print("⏳ 等待伺服器推送 (限時 5 秒)...")
            response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
            data = json.loads(response)
            
            print("\n🔥 伺服器回傳資料：")
            print(json.dumps(data, indent=2, ensure_ascii=False))
            
            if data.get('chip_id') == "test_esp32_001" and data.get('ip') == "127.0.0.1":
                print("\n✨ 測試成功！WS 配對資料獲取與 IP 注入皆正常。")
            else:
                print("\n❌ 收到不符預期的資料內容。")
                
    except TimeoutError:
        print("\n❌ 測試超時：伺服器沒有推送資料。")
    except Exception as e:
        print(f"\n❌ 測試發生異常: {e}")

if __name__ == '__main__':
    asyncio.run(test_pairing())
