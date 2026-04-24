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
    """番茄鐘標籤

    用於對番茄鐘任務進行分類與標記，每個標籤名稱唯一。
    """

    name = models.CharField(max_length=255, unique=True)

    class Meta:
        verbose_name = "標籤"
        verbose_name_plural = "標籤"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class TagCooccurrence(models.Model):
    """標籤共現關聯表

    記錄兩個標籤同時出現在同一個番茄鐘任務的次數，
    用於分析標籤之間的關聯性與使用模式。

    為了避免 (A, B) 與 (B, A) 重複計算，
    設計上強制 tag_a.id < tag_b.id，即 id 較小的標籤存入 tag_a。
    """

    tag_a = models.ForeignKey(
        Tag,
        on_delete=models.CASCADE,
        related_name="cooccurrence_as_a",
        help_text="共現標籤組合中 id 較小的標籤",
    )
    tag_b = models.ForeignKey(
        Tag,
        on_delete=models.CASCADE,
        related_name="cooccurrence_as_b",
        help_text="共現標籤組合中 id 較大的標籤",
    )
    count = models.PositiveIntegerField(default=0, help_text="兩個標籤同時出現的次數")

    class Meta:
        verbose_name = "標籤共現"
        verbose_name_plural = "標籤共現"
        # 確保每一對標籤組合只有一筆記錄
        unique_together = [("tag_a", "tag_b")]
        ordering = ["-count"]

    def __str__(self) -> str:
        return f"{self.tag_a.name} ↔ {self.tag_b.name} ({self.count})"

    @classmethod
    def record_cooccurrence(cls, tags: list["Tag"]) -> None:
        """記錄一組標籤的共現關係

        為傳入的標籤列表中，所有不重複的兩兩組合更新共現計數。
        會自動確保 tag_a.id < tag_b.id 的順序約束。

        Args:
            tags (list[Tag]): 同時出現在同一個番茄鐘中的標籤列表
        """
        from itertools import combinations

        for tag_x, tag_y in combinations(tags, 2):
            # 強制 pk 較小的存入 tag_a，確保唯一性（pk 即 id，Django 保證存在）
            tag_a, tag_b = (tag_x, tag_y) if tag_x.pk < tag_y.pk else (tag_y, tag_x)
            obj, created = cls.objects.get_or_create(
                tag_a=tag_a,
                tag_b=tag_b,
                defaults={"count": 0},
            )
            if not created:
                cls.objects.filter(pk=obj.pk).update(count=models.F("count") + 1)
            else:
                obj.count = 1
                obj.save(update_fields=["count"])

    @classmethod
    def get_related_tags(cls, tag: "Tag") -> models.QuerySet:
        """查詢與指定標籤共現過的所有標籤，依共現次數降冪排列

        Args:
            tag (Tag): 要查詢的目標標籤

        Returns:
            models.QuerySet: 包含相關 TagCooccurrence 記錄的 QuerySet
        """
        return cls.objects.filter(
            models.Q(tag_a=tag) | models.Q(tag_b=tag)
        ).select_related("tag_a", "tag_b").order_by("-count")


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
