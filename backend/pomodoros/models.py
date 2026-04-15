from accounts.models import User
from devices.models import Device
from django.db import models
from django.utils import timezone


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

    class Meta:
        verbose_name = "番茄鐘"
        verbose_name_plural = "番茄鐘"
        ordering = ["-start_time"]

    def __str__(self):
        return f"{self.user} - {self.start_time}"
