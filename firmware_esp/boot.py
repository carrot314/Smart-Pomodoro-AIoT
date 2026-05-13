# This file is executed on every boot (including wake-boot from deepsleep)
#import esp
#esp.osdebug(None)
#import webrepl
#webrepl.start()
import os

import network


def reset_network_interfaces():
    # 強制重置網路介面，確保無殘留連線或 AP 模式
    try:
        sta = network.WLAN(network.STA_IF)
        if sta.active():
            sta.disconnect()
            sta.active(False)
            
        ap = network.WLAN(network.AP_IF)
        if ap.active():
            ap.active(False)
    except Exception as e:
        print("[boot] Reset network error:", e)


def check_config():
    files = os.listdir()
    
    # 如果 config.json 不存在，但 base.json 存在
    if 'config.json' not in files:
        if 'base.json' in files:
            print("[boot] Config missing. Restoring from base.json...")
            try:
                # 採用串流讀寫，避免大文件佔用過多記憶體
                with open('base.json', 'rb') as src:
                    with open('config.json', 'wb') as dst:
                        while True:
                            chunk = src.read(128) # 每次讀取 128 字節
                            if not chunk:
                                break
                            dst.write(chunk)
                print("[boot] Restore successful.")
            except Exception as e:
                print("[boot] Restore failed:", e)
        else:
            print("[boot] Critical Error: Neither config.json nor base.json found!")
    else:
        print("[boot] Config found, proceeding to boot.")

# 執行檢查與重置
reset_network_interfaces()
check_config()