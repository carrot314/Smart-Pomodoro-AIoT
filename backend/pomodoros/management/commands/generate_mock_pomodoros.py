import random
from datetime import datetime, timedelta, timezone

from django.core.management.base import BaseCommand
from django.utils import timezone as django_timezone

from accounts.models import User
from devices.models import Device
from pomodoros.models import Pomodoro
from pomodoros.services import rebuild_user_stats

# 確保產生時區正確
_TZ_TAIPEI = timezone(timedelta(hours=8))

class Command(BaseCommand):
    help = "為指定使用者生成假番茄鐘資料 (Mock Data)"

    def add_arguments(self, parser):
        parser.add_argument(
            "--user",
            type=str,
            required=True,
            help="指定使用者的 user_id 或 username",
        )
        parser.add_argument(
            "--days",
            type=int,
            default=30,
            help="生成過去幾天的資料 (預設 30 天)",
        )
        parser.add_argument(
            "--max-per-day",
            type=int,
            default=8,
            help="每天最多產生幾個番茄鐘 (預設 8 個)",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            help="在生成前清除該使用者的所有現有番茄鐘資料",
        )

    def _generate_cycle_history(self, start_time: datetime):
        """驅動 PomodoroTimer 核心套件，以事件驅動模式產生仿真歷史紀錄。

        採用「跳時間」而非「逐分輪詢」：
        - 每段從 context["trigger_time"] 直接取得自然結束點
        - 學習段以低機率（約 25%）在隨機時間點插入單次 AI / 手動暫停事件
        - 休息段通常不中斷，確保資料密度接近真實使用者行為

        Args:
            start_time (datetime): 番茄鐘模擬的起始時間（含時區）。

        Returns:
            tuple[list[dict], datetime]: (history 列表, 結束時間)
        """
        from unittest.mock import patch

        from pomodoro import PomodoroState, PomodoroSignal, PomodoroTimer

        target_count = random.randint(1, 4)
        mock_ts = {"ts": start_time.timestamp()}

        def mock_time() -> float:
            return mock_ts["ts"]

        with patch("time.time", mock_time):
            timer = PomodoroTimer(context={
                "target_count": target_count,
                "learning_t": 25,
                "short_rest_t": 5,
                "long_rest_t": 15,
                "long_rest_interval": 4,
            })
            timer.start()

            while timer.state != PomodoroState.IDLE:
                trigger_time = timer.context.get("trigger_time")
                segment_end = trigger_time if trigger_time else mock_ts["ts"] + 60

                is_learning = (
                    timer.state == PomodoroState.WORK
                    and timer.session.state == PomodoroState.LEARNING
                )

                # 學習段才可能插入中斷（約 25% 機率、每段最多 1 次）
                if is_learning and random.random() < 0.25:
                    segment_len = segment_end - mock_ts["ts"]
                    # 中斷時間點落在段內的 10%~80% 處，確保前後都有足夠時間
                    pause_at = mock_ts["ts"] + segment_len * random.uniform(0.1, 0.8)

                    # 跳到中斷點
                    mock_ts["ts"] = pause_at
                    pause_reasons = [
                        (201, "AI偵測不到人臉自動暫停"),
                        (202, "AI偵測閉眼睡覺自動暫停"),
                        (102, "按下暫停按鈕"),
                    ]
                    code, msg = random.choice(pause_reasons)
                    timer.update(
                        signal=PomodoroSignal.INTERRUPT,
                        msg=f"[{code}]{msg}",
                        timestamp=mock_ts["ts"],
                    )

                    # 暫停持續 1~10 分鐘
                    pause_duration = random.randint(60, 600)
                    mock_ts["ts"] += pause_duration

                    if code in (201, 202):
                        resume_msg = "[204]AI偵測人員回來自動恢復"
                    else:
                        resume_msg = "[103]按下繼續按鈕"
                    timer.update(
                        signal=PomodoroSignal.START,
                        msg=resume_msg,
                        timestamp=mock_ts["ts"],
                    )
                    # 更新結束點（暫停後 trigger_time 不變，但我們需要等到當前 trigger_time）
                    trigger_time = timer.context.get("trigger_time")
                    segment_end = trigger_time if trigger_time else mock_ts["ts"] + 60

                # 跳到此段自然結束點，觸發 timer 內部的 NEXT 轉換
                mock_ts["ts"] = segment_end
                timer.update(timestamp=mock_ts["ts"])

        return timer.context["history"], datetime.fromtimestamp(mock_ts["ts"], tz=start_time.tzinfo)


    def handle(self, *args, **options):
        user_identifier = options["user"]
        days_back = options["days"]
        max_per_day = options["max_per_day"]
        clear_existing = options["clear"]

        try:
            user = User.objects.get(username=user_identifier)
        except User.DoesNotExist:
            try:
                user = User.objects.get(user_id=user_identifier)
            except User.DoesNotExist:
                self.stderr.write(self.style.ERROR(f"找不到使用者: {user_identifier}"))
                return

        if clear_existing:
            deleted_count, _ = Pomodoro.objects.filter(user=user).delete()
            self.stdout.write(self.style.WARNING(f"已清除 {deleted_count} 筆舊資料。"))

        # 準備一些假標籤
        memo_list = ["", "學習 Python", "閱讀", "工作", "回信", "冥想", "專案開發"]
        
        created_count = 0
        now = datetime.now(_TZ_TAIPEI)

        self.stdout.write(f"開始為使用者 {user.user_id} 產生過去 {days_back} 天的假資料...")

        for day_offset in range(days_back, -1, -1):
            target_date = now - timedelta(days=day_offset)
            
            # 隨機決定今天要做幾個番茄鐘 (0 ~ max_per_day)
            daily_count = random.randint(0, max_per_day)
            
            current_time = target_date.replace(hour=8, minute=0, second=0, microsecond=0)
            
            for _ in range(daily_count):
                # 隨機延遲一下再開始 (0 ~ 60 分鐘)
                delay_minutes = random.randint(0, 60)
                current_time += timedelta(minutes=delay_minutes)
                
                start_time = current_time
                
                # 取得真實循環產生的假歷史
                raw_history, end_time = self._generate_cycle_history(start_time)
                
                p = Pomodoro.objects.create(
                    user=user,
                    device=None,
                    camera=None,
                    start_time=start_time,
                    end_time=end_time,
                    history=raw_history,
                    summary=random.choice(memo_list),
                    is_completed=True,
                    end_reason="FINISH"
                )
                
                # 自動更新指針
                current_time = end_time + timedelta(minutes=random.randint(5, 30)) # 加上額外休息閒置時間
                created_count += 1
                
        self.stdout.write(self.style.SUCCESS(f"成功產生 {created_count} 筆假番茄鐘。"))
        
        # 呼叫重算生涯統計
        self.stdout.write("正在重算生涯統計...")
        stats = rebuild_user_stats(user.user_id)
        
        self.stdout.write(self.style.SUCCESS(f"重算完成！最新統計結果：\n{stats}"))
