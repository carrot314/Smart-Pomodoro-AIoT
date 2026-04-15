"""example.py 番茄鐘同步使用範例

展示如何使用 pomodoro 庫的新版同步 API (start, update)
建立一個實際可運行的番茄鐘，
包含啟動、即時監控、中斷暫停、恢復繼續以及手動停止等操作。
"""

import time

from pomodoro import PomodoroSignal, PomodoroState, PomodoroTimer


def print_status(timer: PomodoroTimer) -> None:
    """列印目前番茄鐘狀態快照的函數"""
    snap = timer.now()
    state = snap["state"]
    sub = snap.get("sub_state") or ""
    rest_type = snap.get("rest_type") or ""
    count = snap["current_count"]
    target = snap["target_count"]
    # cd = int(snap["countdown"]) + 1
    # mins, secs = divmod(cd, 60)
    cd = snap["countdown"]

    # 判斷當前階段的中文標簽
    if state == PomodoroState.PAUSE:
        phase = "⏸ 暫停中"
    elif sub == PomodoroState.LEARNING:
        phase = "📖 學習中"
    elif sub == PomodoroState.REST:
        # 透過 countdown 長度區分短/長休息
        # rest_secs = snap["short_rest_t"] * 60
        phase = "🛏 長休息" if rest_type == PomodoroState.LONG_REST else "☕ 短休息"
    else:
        phase = state

    print(
        # f"  🍅 第 {count}/{target} 輪 | {phase:<8} | 剩餘 {mins:02d}:{secs:02d}",
        f"  🍅 第 {count}/{target} 輪 | {phase:<8} | 剩餘 {cd}",
        end="\r",
    )


def main() -> None:
    """番茄鐘使用範例主程式 (同步版)"""

    print("=" * 50)
    print("  🍅 Smart Pomodoro 同步 API 使用範例")
    print("=" * 50)

    # ── 1. 建立番茄鐘 ──
    # 使用極短的時間設定以便快速展示完整流程
    # target_count=5, long_rest_interval=2:
    #   第 1 輪學習 → 短休息
    #   第 2 輪學習 → 長休息 (2 整除)
    #   ... (以此類推)
    timer = PomodoroTimer(
        context={
            "target_count": 5,  # 目標 5 輪，確保長休息能被觸發
            "current_count": 1,
            "learning_t": 0.05,  # 學習 3 秒 (0.05 分鐘)
            "short_rest_t": 0.05,  # 短休息 3 秒 (0.05 分鐘)
            "long_rest_t": 0.1,  # 長休息 6 秒 (0.1 分鐘)
            "long_rest_interval": 2,  # 每 2 輪進入一次長休息
        }
    )
    print("\n✅ 番茄鐘已建立")
    print("   設定: 學習 ~3s / 短休息 ~3s / 長休息 ~6s / 每 2 輪長休息 / 目標 5 輪\n")

    # ── 2. 啟動番茄鐘 ──
    timer.start()

    # 此處用於控制我們模擬的中斷/復原操作只觸發一次
    interrupted = False
    resumed = False

    start_time = time.time()

    # ── 3. 主迴圈：定期呼叫 update() 以步進狀態 ──
    while timer.state != PomodoroState.IDLE:
        current_time = time.time()
        elapsed = current_time - start_time

        # 模擬在第 4 秒 (通常正在第 2 輪學習) 收到了外部暫停
        if not interrupted and elapsed >= 4.0:
            print("\n\n⏸️  模擬使用者發送中斷訊號...")
            timer.update(signal=PomodoroSignal.INTERRUPT, msg="使用者需要休息一下")
            interrupted = True

        # 模擬暫停經過 2 秒後在第 6 秒恢復
        if interrupted and not resumed and elapsed >= 6.0:
            print("\n\n▶️  模擬恢復運行!")
            timer.update(signal=PomodoroSignal.START, msg="恢復計時")
            resumed = True

        # 這是心跳函數，每次迴圈都必須呼叫它（預設使用當前時間）
        timer.update()

        print_status(timer)

        # 由於是同步展示，可降低查詢頻率即可
        time.sleep(0.1)

    # ── 4. 輸出最終結果 ──
    # 清除 \r 時的殘留字元
    print(" " * 50)

    final = timer.now()
    history = timer.context["history"]
    print("\n" + "=" * 50)
    print("  🏁 番茄鐘結束！")
    import json

    print(json.dumps(final, indent=2))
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
            print(f"    {key:<20}: [{len(value)} 筆紀錄]")
        elif isinstance(value, float) and "time" in key:
            print(f"    {key:<20}: {value:.2f}")
        else:
            print(f"    {key:<20}: {value}")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    main()
