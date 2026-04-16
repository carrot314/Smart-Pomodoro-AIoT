import socket

# 配置監聽資訊
UDP_IP = "0.0.0.0"  # 代表監聽所有可用的網路介面
UDP_PORT = 50005#

# 建立 Socket 物件
#  socket.AF_INET 表示使用 IPv4# socket.SOCK_DGRAM 表示使用 UDP 協議
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

try: 
   # 將 Socket 綁定到指定的 IP 與 端口 
   sock.bind((UDP_IP, UDP_PORT)) 
   print(f"UDP 伺服器已啟動，正在監聽端口 {UDP_PORT}...") 

   while True: 
       # 接收資料，1024 是緩衝區大小 (bytes) 
       # data 是收到的內容，addr 是傳送者的 (IP, Port) 
       data, addr = sock.recvfrom(1024) 
        
       # 嘗試解碼並顯示訊息 
       message = data.decode('utf-8', errors='ignore') 
       print(f"來自 {addr} 的訊息: {message}")

except KeyboardInterrupt: 
   print("\n伺服器已手動停止。")
finally: 
   sock.close()