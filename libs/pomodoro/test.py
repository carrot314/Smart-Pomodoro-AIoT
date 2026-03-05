import asyncio

# 引入你定義好的對外接口
from pomodoro import PomodoroSignal, PomodoroTimer


async def main():
    print("=== 番茄鐘系統初始化 ===")

    # 1. 為了方便測試，我們自訂一下 Context (把時間縮短)
    test_context = {
        "start_time": None,
        "target_count": 6,  # 只跑 2 次循環就結束
        "current_count": 1,
        "learning_t": 0.1,  # 學習時間設為 0.1 分鐘 (6 秒) 方便觀察
        "short_rest_t": 0.05,  # 短休息設為 3 秒
        "long_rest_t": 0.1,
        "long_rest_interval": 4,
        "countdown": 0,
        "history": [],
    }

    # 初始化主狀態機
    timer = PomodoroTimer(context=test_context)

    # 2. 【關鍵】因為 timer.start() 裡面有 while 迴圈會一直跑
    # 我們必須把它丟到背景任務去執行，主程式才能繼續往下走
    timer_task = asyncio.create_task(timer.start())

    print("\n=== 開始模擬外部監聽 (UI/主程式) ===")
    # 3. 模擬前端或主程式每秒去查詢一次番茄鐘的狀態
    for i in range(50):
        await asyncio.sleep(1)
        # 取得當前狀態快照
        status = timer.now()
        print(
            f"[第 {i+1} 秒] 狀態: {status['state']:<5} | 子狀態: {status['sub_state']:<5} "
            + f"| 第 {status['current_count']} 次循環 | 剩餘: {status['countdown']} 秒"
        )

    print("\n=== 模擬使用者手動停止 ===")
    # 4. 透過非同步佇列發送事件
    await timer.send_event(PomodoroSignal.STOP, "使用者覺得累了")

    # 等待背景任務完全結束
    await timer_task
    print("番茄鐘已結束運作！")


if __name__ == "__main__":
    # 啟動非同步事件迴圈
    asyncio.run(main())
