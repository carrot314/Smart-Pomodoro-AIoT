import secrets

from accounts.models import User
from django.db import models


class Device(models.Model):
    id = models.BigAutoField(primary_key=True)
    device_name = models.CharField(max_length=255, help_text="裝置名稱")
    device_type = models.CharField(max_length=255, help_text="裝置類型")
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        help_text="裝置所屬用戶",
    )
    # 認證用的 Token 直接存在這裡
    key = models.CharField(max_length=64, unique=True, db_index=True, editable=False)
    is_active = models.BooleanField(default=True, help_text="是否啟用")

    def __str__(self):
        return str(self.id)

    def save(self, *args, **kwargs):
        if not self.key:
            self.key = secrets.token_hex(32)
        super().save(*args, **kwargs)
