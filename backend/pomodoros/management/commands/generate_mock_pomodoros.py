"""番茄鐘假資料生成工具

使用 Django Management Command 介面，驅動 PomodoroTimer 核心套件，
以事件驅動模式產生高仿真的番茄鐘歷史數據並寫入資料庫。

用法::

    uv run python manage.py generate_mock_pomodoros --user admin --days 30 --max-per-day 5
    uv run python manage.py generate_mock_pomodoros --user admin --days 7 --clear
"""
import random
from datetime import datetime, timedelta, timezone

from django.core.management.base import BaseCommand

from accounts.models import User
from pomodoros.action_codes import ActionCode
from pomodoros.models import Pomodoro, Tag, TagCooccurrence
from pomodoros.services import rebuild_user_stats

# ── 常數 ────────────────────────────────────────────────────────

_TZ_TAIPEI = timezone(timedelta(hours=8))

# Tag 分組詞庫：每個番茄鐘只從同一組中選取 0~5 個 tag
# ─────────────────────────────────────────────────────────────
# 分組依據：「在同一個番茄鐘 session 裡會同時涉及的內容」
# 同一組的 tag 是「一件事的不同角度」，而非「同類型但不同事」
# ─────────────────────────────────────────────────────────────
_TAG_GROUPS: list[list[str]] = [
    # Python/Django Web 後端開發 session
    ["Python", "Django", "後端開發", "API設計", "資料庫"],
    # 刷題 / 演算法練習 session
    ["LeetCode", "刷題", "演算法", "資料結構", "程式設計"],
    # 英語學習 session（聽說讀寫都圍繞英語）
    ["英文閱讀", "英文寫作", "英文", "英文聽力", "單字記憶"],
    # 日語學習 session
    ["日語", "日文文法", "JLPT備考", "漢字練習", "背單字"],
    # 學術論文 / 研究 session
    ["論文", "文獻閱讀", "數學推導", "研究筆記", "學術寫作"],
    # 職場工作 session（同一工作項目的不同子任務）
    ["工作規劃", "回信", "開會準備", "會議記錄", "報告撰寫"],
    # 閱讀 + 整理筆記 session
    ["閱讀", "書摘", "筆記整理", "複習", "心得撰寫"],
    # 側專案開發 session
    ["側專案", "產品規劃", "功能開發", "UI設計", "文件撰寫"],
    # 冥想 / 正念 session（獨立的心理放鬆活動）
    ["冥想", "正念練習", "呼吸訓練"],
    # 健身計劃 session（獨立的體能規劃活動）
    ["健身計劃", "訓練日誌", "飲食紀錄"],
]

# msg 備注池（None 代表只留代碼，不附加備注文字）
_PAUSE_NOTES: list[str | None] =[
    None, None, "去喝水", "接電話", "有點睏", "伸展一下", "回個訊息",
]
_RESUME_NOTES: list[str | None] =[
    None, None, "繼續了", "回來了", "好多了",
]
_LEARNING_NOTES: list[str] =[
    "這段有點難", "思路卡住了", "剛才走神", "記一下靈感",
    "快到了！", "今天狀態不錯", "有點想睡",
]
_SUMMARY_POOL: list[str] =[
    "", "", "",  # 空白機率較高
    "學習 Python", "讀完第三章", "寫完報告初稿",
    "整理會議記錄", "刷了幾道題", "看完那篇論文",
    "今天專注度不錯", "狀態一般，勉強完成", "心情不好，還是完成了",
]

# 「未完成」的番茄鐘佔總體的比例
_INCOMPLETE_RATIO = 0.05


class Command(BaseCommand):
    """為指定使用者生成假番茄鐘資料 (Mock Data)。"""

    help = "為指定使用者生成假番茄鐘資料 (Mock Data)"

    def add_arguments(self, parser) -> None:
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

    # ── Tag 初始化 ───────────────────────────────────────────────

    def _ensure_tags(self) -> dict[int, list[Tag]]:
        """確保 Tag 詞庫已存在於資料庫，回傳依組別索引的 Tag 列表字典。

        Returns:
            dict[int, list[Tag]]: 以組別索引為鍵、Tag 物件列表為值的字典。
        """
        groups: dict[int, list[Tag]] = {}
        for group_idx, names in enumerate(_TAG_GROUPS):
            groups[group_idx] =[]
            for name in names:
                tag, _ = Tag.objects.get_or_create(name=name)
                groups[group_idx].append(tag)
        return groups

    # ── History 生成（完整番茄鐘）───────────────────────────────

    def _generate_complete_history(
        self, start_time: datetime
    ) -> tuple[list[dict], datetime]:
        """驅動 PomodoroTimer 核心套件，以事件驅動模式產生完整完成的番茄鐘紀錄。

        採用「跳時間」而非「逐分輪詢」：

        - 每段從 ``context["trigger_time"]`` 直接取得自然結束點。
        - 學習段以低機率（約 25%）在隨機時間點插入**單次** AI / 手動暫停事件。
        - msg 格式遵循 ``ActionCode.build_msg()``：``[代號]`` 或 ``[代號]備注``，
          不附帶行為說明文字（說明由查表函式負責）。
        - 休息段通常不中斷，確保資料密度接近真實使用者行為。

        Args:
            start_time (datetime): 番茄鐘模擬的起始時間（含時區）。

        Returns:
            tuple[list[dict], datetime]: (history 列表, 結束時間)
        """
        from unittest.mock import patch

        from pomodoro import PomodoroSignal, PomodoroState, PomodoroTimer

        target_count = random.randint(1, 4)
        mock_ts: dict[str, float] = {"ts": start_time.timestamp()}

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

                if is_learning and random.random() < 0.25:
                    # ── 插入暫停事件（每段最多一次）─────────────
                    segment_len = segment_end - mock_ts["ts"]
                    pause_at = mock_ts["ts"] + segment_len * random.uniform(0.1, 0.8)
                    mock_ts["ts"] = pause_at

                    pause_code = random.choice([
                        ActionCode.NOFACE,
                        ActionCode.SLEEP,
                        ActionCode.USER_PAUSE,
                    ])
                    timer.update(
                        signal=PomodoroSignal.INTERRUPT,
                        msg=ActionCode.build_msg(pause_code, random.choice(_PAUSE_NOTES)),
                        timestamp=mock_ts["ts"],
                    )

                    # 暫停持續 1~10 分鐘
                    mock_ts["ts"] += random.randint(60, 600)

                    resume_code = (
                        ActionCode.AI_RESUME
                        if pause_code in (ActionCode.NOFACE, ActionCode.SLEEP)
                        else ActionCode.USER_RESUME
                    )
                    timer.update(
                        signal=PomodoroSignal.START,
                        msg=ActionCode.build_msg(resume_code, random.choice(_RESUME_NOTES)),
                        timestamp=mock_ts["ts"],
                    )
                    trigger_time = timer.context.get("trigger_time")
                    segment_end = trigger_time if trigger_time else mock_ts["ts"] + 60

                elif is_learning and random.random() < 0.15:
                    # ── 插入使用者隨手備注（不中斷計時，純記錄）──
                    note_at = (
                        mock_ts["ts"]
                        + (segment_end - mock_ts["ts"]) * random.uniform(0.2, 0.9)
                    )
                    mock_ts["ts"] = note_at
                    timer.update(
                        msg=ActionCode.build_msg(
                            ActionCode.USER_NOTE, random.choice(_LEARNING_NOTES)
                        ),
                        timestamp=mock_ts["ts"],
                    )

                # 跳到此段自然結束點，觸發套件內部的 NEXT 轉換
                mock_ts["ts"] = segment_end
                timer.update(timestamp=mock_ts["ts"])

        return (
            timer.context["history"],
            datetime.fromtimestamp(mock_ts["ts"], tz=start_time.tzinfo),
        )

    # ── History 生成（中途放棄）─────────────────────────────────

    def _generate_incomplete_history(
        self, start_time: datetime
    ) -> tuple[list[dict], datetime]:
        """驅動 PomodoroTimer，模擬使用者中途主動停止的未完成番茄鐘紀錄。

        在第一個學習段的 10%~90% 處隨機發送 STOP 信號，
        代表使用者在專注過程中放棄本次任務。

        Args:
            start_time (datetime): 番茄鐘模擬的起始時間（含時區）。

        Returns:
            tuple[list[dict], datetime]: (history 列表, 結束時間)
        """
        from unittest.mock import patch

        from pomodoro import PomodoroSignal, PomodoroTimer

        mock_ts: dict[str, float] = {"ts": start_time.timestamp()}

        def mock_time() -> float:
            return mock_ts["ts"]

        with patch("time.time", mock_time):
            timer = PomodoroTimer(context={
                "target_count": random.randint(1, 4),
                "learning_t": 25,
                "short_rest_t": 5,
                "long_rest_t": 15,
                "long_rest_interval": 4,
            })
            timer.start()

            # 取第一段 LEARNING 的結束點
            trigger_time = timer.context.get("trigger_time", mock_ts["ts"] + 25 * 60)
            segment_len = trigger_time - mock_ts["ts"]

            # 在 10%~90% 處停止
            stop_at = mock_ts["ts"] + segment_len * random.uniform(0.1, 0.9)
            mock_ts["ts"] = stop_at

            stop_notes =[None, "臨時有事", "今天先到這", "狀態太差了", "有急事"]
            timer.update(
                signal=PomodoroSignal.STOP,
                msg=ActionCode.build_msg(ActionCode.USER_STOP, random.choice(stop_notes)),
                timestamp=mock_ts["ts"],
            )

        end_time = datetime.fromtimestamp(mock_ts["ts"], tz=start_time.tzinfo)
        return timer.context["history"], end_time

    # ── 主入口 ───────────────────────────────────────────────────

    def handle(self, *args, **options) -> None:
        """執行假資料生成流程。

        Args:
            *args: 不使用。
            **options: Django 解析後的命令列選項。
        """
        user_identifier: str = options["user"]
        days_back: int = options["days"]
        max_per_day: int = options["max_per_day"]
        clear_existing: bool = options["clear"]

        # ── 查詢使用者 ──────────────────────────────────────────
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
            TagCooccurrence.objects.all().delete()
            self.stdout.write(self.style.WARNING(f"已清除 {deleted_count} 筆舊資料與共現紀錄。"))

        tag_groups = self._ensure_tags()

        # ── 生成資料 ────────────────────────────────────────────
        created_count = 0
        incomplete_count = 0
        now = datetime.now(_TZ_TAIPEI)
        self.stdout.write(
            f"開始為使用者 {user.user_id} 產生過去 {days_back} 天的假資料..."
        )

        for day_offset in range(days_back, -1, -1):
            target_date = now - timedelta(days=day_offset)
            daily_count = random.randint(0, max_per_day)
            current_time = target_date.replace(
                hour=8, minute=0, second=0, microsecond=0
            )

            for _ in range(daily_count):
                # 隨機間隔再開始下一個番茄鐘（0~60 分鐘）
                current_time += timedelta(minutes=random.randint(0, 60))

                # 以 5% 機率模擬未完成的番茄鐘
                is_incomplete = random.random() < _INCOMPLETE_RATIO

                if is_incomplete:
                    raw_history, end_time = self._generate_incomplete_history(
                        current_time
                    )
                    is_completed = False
                    end_reason = "USER_STOP"
                else:
                    raw_history, end_time = self._generate_complete_history(
                        current_time
                    )
                    is_completed = True
                    end_reason = "COMPLETED"

                pomodoro = Pomodoro.objects.create(
                    user=user,
                    device=None,
                    camera=None,
                    start_time=current_time,
                    end_time=end_time,
                    history=raw_history,
                    summary=random.choice(_SUMMARY_POOL),
                    is_completed=is_completed,
                    end_reason=end_reason,
                )

                # 以約 1/6 的機率不綁定標籤（維持原有的無標籤機率）
                if random.randint(0, 5) > 0:
                    # 先隨機選定一個組別
                    group = random.choice(list(tag_groups.values()))
                    
                    # 策略A：分組的第一個元素固定為主 Tag
                    main_tag = group[0]
                    
                    # 從剩餘的標籤中隨機添加 0 到 3 個
                    sub_tags_pool = group[1:]
                    additional_count = random.randint(0, 3)
                    chosen_sub_tags = random.sample(
                        sub_tags_pool, 
                        min(additional_count, len(sub_tags_pool))
                    )
                    
                    # 合併主 Tag 與子 Tag
                    chosen = [main_tag] + chosen_sub_tags
                    pomodoro.tags.set(chosen)
                    
                    if len(chosen) >= 2:
                        TagCooccurrence.record_cooccurrence(chosen)

                # 完成後閒置 5~30 分鐘再開始下一輪
                current_time = end_time + timedelta(minutes=random.randint(5, 30))
                created_count += 1
                if is_incomplete:
                    incomplete_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"成功產生 {created_count} 筆番茄鐘"
                f"（完成 {created_count - incomplete_count} 筆、"
                f"未完成 {incomplete_count} 筆）。"
            )
        )

        # 未完成的番茄鐘不計入生涯統計，重算確保數字正確
        self.stdout.write("正在重算生涯統計...")
        stats = rebuild_user_stats(user.user_id)
        self.stdout.write(self.style.SUCCESS(f"重算完成！最新統計結果：\n{stats}"))
