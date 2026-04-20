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
                
                # 模擬番茄鐘執行: 25 分鐘
                focus_minutes = 25
                end_time = start_time + timedelta(minutes=focus_minutes)
                
                # 構建假歷史
                # 此處模擬正常的雙層狀態機會產生的歷史紀錄
                raw_history = [
                    {"time": start_time.timestamp(), "change": [0, 2], "msg": None}, # IDLE -> WORK
                    {"time": start_time.timestamp(), "change": [2, 21], "msg": None}, # WORK -> LEARNING
                    {"time": end_time.timestamp(), "change": [21, 22], "msg": None}, # LEARNING -> REST
                    {"time": end_time.timestamp(), "change": [22, 0], "msg": "[104]已完成目標循環次數"}, # REST -> IDLE (或正常結束)
                ]
                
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
                current_time = end_time + timedelta(minutes=5) # 加上休息時間
                created_count += 1
                
        self.stdout.write(self.style.SUCCESS(f"成功產生 {created_count} 筆假番茄鐘。"))
        
        # 呼叫重算生涯統計
        self.stdout.write("正在重算生涯統計...")
        stats = rebuild_user_stats(user.user_id)
        
        self.stdout.write(self.style.SUCCESS(f"重算完成！最新統計結果：\n{stats}"))
