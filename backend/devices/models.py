# devices/models.py
import secrets

from accounts.models import User
from django.db import models


class Device(models.Model):
    # 定義選項類別 (建議使用 TextChoices，語意清晰且易於管理)
    class DeviceType(models.TextChoices):
        POMODORO = "pomodoro", "番茄鐘"
        CAMERA = "camera", "攝影機"
        OTHER = "other", "其他"

    id = models.BigAutoField(primary_key=True)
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

    class Meta:
        verbose_name = "裝置"
        verbose_name_plural = "裝置列表"
        db_table_comment = "裝置"
        ordering = ["id"]

    def __str__(self):
        return str(self.id)

    def save(self, *args, **kwargs):
        if not self.key:
            self.key = secrets.token_hex(32)
        super().save(*args, **kwargs)
