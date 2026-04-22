from django.db import models
from django.utils import timezone

from accounts.models import User
from devices.models import Device


class EndReason(models.TextChoices):
    """番茄鐘結束原因枚舉

    用於精確描述 is_completed=False 時的具體原因，
    避免「進行中」與「非正常結束」混用同一個 False 值。

    - IN_PROGRESS:  番茄鐘仍在進行中（預設值）
    - COMPLETED:    正常完成全部目標輪次（is_completed=True）
    - USER_STOP:    用戶主動按下停止
    - DISCONNECTED: WebSocket 連線斷開導致中止
    """

    IN_PROGRESS  = "IN_PROGRESS",  "進行中"
    COMPLETED    = "COMPLETED",    "正常完成"
    USER_STOP    = "USER_STOP",    "用戶手動停止"
    DISCONNECTED = "DISCONNECTED", "連線中斷"


# Create your models here.
class Tag(models.Model):
    name = models.CharField(max_length=255, unique=True)

    class Meta:
        verbose_name = "標籤"
        verbose_name_plural = "標籤"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Pomodoro(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="pomodoros",
        help_text="使用者",
    )
    device = models.ForeignKey(
        Device,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="pomodoros",
        help_text="執行番茄鐘的裝置",
    )
    camera = models.ForeignKey(
        Device,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="camera",
        help_text="攝影裝置",
    )
    start_time = models.DateTimeField(default=timezone.now, help_text="開始時間")
    end_time = models.DateTimeField(null=True, blank=True, help_text="結束時間")
    history = models.JSONField(default=list, help_text="歷史紀錄")
    tags = models.ManyToManyField(Tag, blank=True, help_text="標籤")
    summary = models.TextField(blank=True, help_text="摘要")
    is_completed = models.BooleanField(default=False, help_text="是否完成")
    end_reason = models.CharField(
        max_length=20,
        choices=EndReason.choices,
        default=EndReason.IN_PROGRESS,
        help_text="結束原因",
    )

    class Meta:
        verbose_name = "番茄鐘"
        verbose_name_plural = "番茄鐘"
        ordering = ["-start_time"]

    def __str__(self):
        return f"{self.user} - {self.start_time}"
