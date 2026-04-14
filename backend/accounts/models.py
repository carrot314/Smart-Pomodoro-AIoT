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

    REQUIRED_FIELDS = ["user_id", "email"]

    def __str__(self):
        return self.user_id

    def save(self, *args, **kwargs):
        # 自動同步 username 和 user_id，減少維護麻煩
        if not self.username:
            self.username = self.user_id
        super().save(*args, **kwargs)
