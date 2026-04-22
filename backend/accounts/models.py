# Create your models here.
# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models
from filesmanage.models import ImageFile

from accounts.validators import ASCIIUserIDValidator


class User(AbstractUser):
    user_id_validator = ASCIIUserIDValidator()

    username = models.CharField(  # type: ignore[assignment]
        max_length=150,
        unique=True,
        help_text="使用者顯示名稱，支援多語言文字（中文、英文等），長度 150 字以內",
    )

    user_id = models.CharField(
        primary_key=True,
        max_length=20,
        unique=True,
        validators=[user_id_validator],
        help_text="限制20字符，只能使用英文字母和數字",
    )

    profile_picture = models.ForeignKey(
        ImageFile,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        help_text="用戶頭圖",
    )

    # ── 生涯統計欄位（由 pomodoros.services.update_user_stats 維護）──
    total_focus_minutes = models.FloatField(
        default=0.0,
        help_text="全部總專注時長（分鐘），每次番茄鐘完成時累加",
    )
    current_streak = models.IntegerField(
        default=0,
        help_text="目前連續完成天數（連續幾天有至少一筆 is_completed=True 的番茄鐘）",
    )
    longest_streak = models.IntegerField(
        default=0,
        help_text="歷史連續完成最高紀錄（天數）",
    )
    last_completed_date = models.DateField(
        null=True,
        blank=True,
        help_text="最後一次成功完成番茄鐘的日期（用於維護 current_streak）",
    )

    REQUIRED_FIELDS = ["user_id", "email"]

    def __str__(self):
        return self.user_id

    def save(self, *args, **kwargs):
        # 自動同步 username 和 user_id，減少維護麻煩
        if not self.username:
            self.username = self.user_id
        super().save(*args, **kwargs)
