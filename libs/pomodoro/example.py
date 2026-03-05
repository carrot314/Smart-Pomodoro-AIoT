"""example.py 番茄鐘使用範例

展示如何使用 pomodoro 庫建立一個實際可運行的番茄鐘，
包含啟動、即時監控、中斷暫停、恢復繼續以及手動停止等操作。
"""

import asyncio

from pomodoro import PomodoroSignal, PomodoroState, PomodoroTimer


async def monitor(timer: PomodoroTimer, interval: float = 1.0) -> None:
    """持續監控番茄鐘狀態並輸出至終端

    Args:
        timer (PomodoroTimer): 番茄鐘主狀態機實例
        interval (float): 每次查詢間隔秒數
    """
    while timer.state != PomodoroState.IDLE:
        snap = timer.now()
        state = snap["state"]
        sub = snap.get("sub_state") or ""
        count = snap["current_count"]
        target = snap["target_count"]
        cd = int(snap["countdown"])
        mins, secs = divmod(cd, 60)

        # 判斷當前階段的中文標簽
        if state == "PAUSE":
            phase = "⏸ 暫停中"
        elif sub == "LEARNING":
            phase = "📖 學習中"
        elif sub == "REST":
            # 透過 countdown 長度區分短/長休息
            rest_secs = snap["short_rest_t"] * 60
            phase = "🛏 長休息" if cd > rest_secs else "☕ 短休息"
        else:
            phase = state

        print(
            f"  🍅 第 {count}/{target} 輪 | {phase:<8} | " f"剩餘 {mins:02d}:{secs:02d}"
        )
        await asyncio.sleep(interval)


async def main() -> None:
    """番茄鐘使用範例主程式"""

    print("=" * 50)
    print("  🍅 Smart Pomodoro 使用範例")
    print("=" * 50)

    # ── 1. 建立番茄鐘 ──
    # 使用極短的時間設定以便快速展示完整流程
    # target_count=5, long_rest_interval=2:
    #   第 1 輪學習 → 短休息
    #   第 2 輪學習 → 長休息 (2 整除)
    #   第 3 輪學習 → 短休息
    #   第 4 輪學習 → 長休息 (4 整除)
    #   第 5 輪學習 → 結束
    timer = PomodoroTimer(
        context={
            "start_time": None,
            "target_count": 5,  # 目標 5 輪，確保長休息能被觸發
            "current_count": 1,
            "learning_t": 0.07,  # 學習 ~4 秒 (0.07 分鐘)
            "short_rest_t": 0.03,  # 短休息 ~2 秒 (0.03 分鐘)
            "long_rest_t": 0.07,  # 長休息 ~4 秒 (0.07 分鐘)
            "long_rest_interval": 2,  # 每 2 輪進入一次長休息
            "countdown": 0,
            "history": [],
        }
    )
    print("\n✅ 番茄鐘已建立")
    print("   設定: 學習 ~4s / 短休息 ~2s / 長休息 ~4s / 每 2 輪長休息 / 目標 5 輪\n")

    # ── 2. 啟動番茄鐘 (背景任務) ──
    timer_task = asyncio.create_task(timer.start())
    monitor_task = asyncio.create_task(monitor(timer))

    # ── 3. 運行 3 秒後中斷暫停 ──
    await asyncio.sleep(3)
    print("\n⏸️  使用者發送中斷訊號...")
    await timer.send_event(PomodoroSignal.INTERRUPT, "使用者需要休息一下")
    await timer_task  # 等待 start() 結束
    await asyncio.sleep(0.5)  # 讓 monitor 印完最後一行
    monitor_task.cancel()
    try:
        await monitor_task
    except asyncio.CancelledError:
        pass
    print(f"   目前狀態: {timer.now()['state']}")

    # ── 4. 暫停 2 秒後恢復 ──
    print("\n💤 暫停中... (等待 2 秒)")
    await asyncio.sleep(2)
    print("▶️  恢復運行!")
    timer_task = asyncio.create_task(timer.start())
    monitor_task = asyncio.create_task(monitor(timer))

    # ── 5. 讓番茄鐘自然跑完 ──
    await timer_task
    await asyncio.sleep(0.5)
    monitor_task.cancel()
    try:
        await monitor_task
    except asyncio.CancelledError:
        pass

    # ── 6. 輸出最終結果 ──
    final = timer.now()
    history = timer.context["history"]
    print("\n" + "=" * 50)
    print("  🏁 番茄鐘結束！")
    print("=" * 50)
    print(f"  最終狀態: {final['state']}")
    print(f"  完成輪數: {final['current_count']}")

    # 美化歷史紀錄輸出
    print(f"\n  📜 歷史紀錄 ({len(history)} 筆轉換):")
    for i, h in enumerate(history, 1):
        f, t = h["change"]
        msg = h.get("msg") or ""
        msg_str = f" - 備註: {msg}" if msg else ""
        print(
            f"    [{i:02d}] {PomodoroState.get_name(f):<8} → "
            f"{PomodoroState.get_name(t):<8}{msg_str}"
        )

    # 美化最終上下文輸出 (Context)
    print("\n  📦 最終完整上下文 (Context Snapshot):")
    print("  " + "-" * 48)
    for key, value in final.items():
        if key == "history":
            # 歷史紀錄上面印過了，這裡只顯示數量避免洗版
            print(f"    {key:<20}: [{len(value)} 筆紀錄]")
        elif isinstance(value, float) and key == "start_time":
            # 將時間戳稍微格式化，去掉過長的小數位
            print(f"    {key:<20}: {value:.2f}")
        else:
            # 一般數值或字串對齊輸出
            print(f"    {key:<20}: {value}")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
