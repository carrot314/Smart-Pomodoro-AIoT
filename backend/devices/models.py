# devices/models.py
import secrets
from typing import Any

from accounts.models import User
from django.db import models
from django.utils import timezone


class Device(models.Model):
    """裝置模型

    表示一個物聯網裝置，如番茄鐘、攝影機等。

    Attributes:
        id (str): 裝置芯片ID。
        device_name (str): 裝置名稱。
        device_type (str): 裝置類型。
        owner (User): 裝置所屬用戶。
        key (str): 裝置認證用的 Token。
        is_active (bool): 裝置是否啟用。
    """

    # 定義選項類別 (建議使用 TextChoices，語意清晰且易於管理)
    class DeviceType(models.TextChoices):
        POMODORO = "pomodoro", "番茄鐘"
        CAMERA = "camera", "攝影機"
        OTHER = "other", "其他"

    id = models.CharField(max_length=16, help_text="裝置芯片ID", primary_key=True)
    device_name = models.CharField(max_length=255, help_text="裝置名稱")

    # 將 choices 參數加入 device_type 欄位
    device_type = models.CharField(
        max_length=50,
        choices=DeviceType.choices,
        default=DeviceType.OTHER,
        help_text="裝置類型",
    )
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        help_text="裝置所屬用戶",
    )
    # 認證用的 Token 直接存在這裡
    key = models.CharField(max_length=64, unique=True, db_index=True, editable=False)
    is_active = models.BooleanField(default=True, help_text="是否啟用")
    is_online = models.BooleanField(default=False, help_text="是否在線")
    last_seen = models.DateTimeField(default=timezone.now, help_text="最後上線時間")
    is_provisioned = models.BooleanField(
        default=False, help_text="設備是否已成功領取Key"
    )

    class Meta:
        verbose_name = "裝置"
        verbose_name_plural = "裝置列表"
        db_table_comment = "裝置"
        ordering = ["id"]

    def __str__(self) -> str:
        """回傳裝置的文字表示

        Returns:
            str: 裝置的 ID 字串
        """
        return self.device_name

    def save(self, *args: Any, **kwargs: Any) -> None:
        """儲存裝置實例

        如果實例尚未配置 `key`，則會自動生成一組隨機 Token。

        Args:
            *args: 可變長度參數。
            **kwargs: 關鍵字參數。

        Returns:
            None
        """
        if not self.key:
            self.key = secrets.token_hex(32)
        super().save(*args, **kwargs)
