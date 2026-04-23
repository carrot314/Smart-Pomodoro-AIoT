# backend/devices/broadcaster.py
import json
import select
import socket
import sys
import time

import psutil

# TODO: UDP 廣播通訊埠，將來需將此規範化為配置文件
BROADCAST_PORT: int = 50000

# TODO: 接收 Django 指令的本機通訊埠，將來需將此規範化為配置文件
CONTROL_PORT: int = 50001  # 【新增】專門用來接收 Django 指令的本機通訊埠

# TODO: 廣播發送間隔（秒），將來需將此規範化為配置文件
BROADCAST_INTERVAL: int = 5


def get_broadcast_addresses():
    """獲取所有作用中網卡的廣播地址"""
    broadcast_addrs = set()
    interfaces = psutil.net_if_addrs()

    for interface_name, snics in interfaces.items():
        # 排除 loopback (127.0.0.1)
        if interface_name.startswith("lo"):
            continue

        for snic in snics:
            # 只找 IPv4 的廣播地址
            if snic.family == socket.AF_INET and snic.broadcast:
                broadcast_addrs.add(snic.broadcast)

    # 如果真的沒抓到，保底使用全域廣播
    return list(broadcast_addrs) if broadcast_addrs else ["<broadcast>"]


def get_local_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("1.1.1.1", 1))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def start_broadcasting() -> None:
    # 1. 建立控制用 Socket (兼作防重複啟動的 Singleton Lock)
    control_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # 綁定本機 Port。如果被佔用會拋出 OSError
        control_sock.bind(("127.0.0.1", CONTROL_PORT))
    except OSError:
        # 代表已經有一個 broadcaster 正在運行，直接安全退出！
        sys.exit(0)

    # 2. 建立廣播用 Socket
    broadcast_sock = socket.socket(
        socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP
    )
    broadcast_sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    last_broadcast_time = 0

    while True:
        try:
            current_time = time.time()

            if current_time - last_broadcast_time >= BROADCAST_INTERVAL:
                message = {
                    "code": 0,
                    # TODO: 從配置文件讀取
                    # "url": "",
                    "port": 8080,
                }
                payload = json.dumps(message).encode("utf-8")

                # 【修改點】針對所有網段發送
                target_addrs = get_broadcast_addresses()
                for addr in target_addrs:
                    try:
                        broadcast_sock.sendto(payload, (addr, BROADCAST_PORT))
                        # print(f"已向 {addr} 發送廣播") # 除錯用
                    except Exception as e:
                        print(f"向 {addr} 發送失敗: {e}")

                last_broadcast_time = current_time

            # 【監聽指令邏輯】使用 select 檢查是否有 Django 送來的指令 (Timeout 設 1 秒避免卡死)
            ready_to_read, _, _ = select.select([control_sock], [], [], 1.0)

            if ready_to_read:
                data, addr = control_sock.recvfrom(1024)
                command = data.decode("utf-8").strip()

                if command == "STOP":
                    break  # 收到停止指令，打破迴圈，優雅下班
                elif command == "PING":
                    # 收到狀態查詢，回傳 PONG
                    control_sock.sendto(b"PONG", addr)

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"廣播發生錯誤: {e}")
            time.sleep(1)

    # 關閉 Socket 釋放資源
    control_sock.close()
    broadcast_sock.close()


if __name__ == "__main__":
    start_broadcasting()
