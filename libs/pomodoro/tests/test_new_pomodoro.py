"""test_new_pomodoro.py - 測試建立並執行一個新的同步番茄鐘"""

import time

from pomodoro import PomodoroState, PomodoroTimer


def main():
    print("=" * 40)
    print("🍅 建立並測試兩個番茄鐘 🍅")
    print("=" * 40)

    # 第一個番茄鐘
    print("\n\n--- 執行第一個番茄鐘 ---")
    timer1 = PomodoroTimer(
        context={
            "target_count": 1,
            "learning_t": 0.05,
            "short_rest_t": 0.05,
            "long_rest_interval": 4,
        }
    )
    
    timer1.start()
    start_time = time.time()
    
    while timer1.state != PomodoroState.IDLE:
        timer1.update()
        current = timer1.now()
        # import json
        # print(json.dumps(current, indent=2))
        cd = int(current.get('countdown', 0))
        print(f"[Timer 1] 狀態: {current['state']} | 倒數: {cd}s", end="\r")
        time.sleep(0.5)

    print("\n✅ 第一個番茄鐘執行結束！")
    print(f"[Timer 1] History 筆數: len({len(timer1.context['history'])})")

    # 第二個番茄鐘
    print("\n\n--- 執行第二個番茄鐘 ---")
    timer2 = PomodoroTimer(
        context={
            "target_count": 1,
            "learning_t": 0.05,
            "short_rest_t": 0.05,
            "long_rest_interval": 4,
        }
    )
    
    print(f"[Timer 2] 初始 History 筆數 (應該要是 0): {len(timer2.context.get('history', []))}")
    assert len(timer2.context.get("history", [])) == 0, "第二個番茄鐘的歷史被第一個污染了！"

    timer2.start()
    
    while timer2.state != PomodoroState.IDLE:
        timer2.update()
        current = timer2.now()
        cd = int(current.get('countdown', 0))
        print(f"[Timer 2] 狀態: {current['state']} | 倒數: {cd}s", end="\r")
        time.sleep(0.5)

    print("\n✅ 第二個番茄鐘執行結束！")
    print(f"[Timer 2] History 筆數: len({len(timer2.context['history'])})")

    print("\n🎉 測試完成，連續執行兩個番茄鐘之間不會互相干擾！")

if __name__ == "__main__":
    main()