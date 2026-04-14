from typing import Any  # 建議導入 Optional 以相容舊版或更明確

from django.contrib.auth.backends import ModelBackend
from django.http import HttpRequest

from accounts.models import User


class UseridOrEmailBackend(ModelBackend):
    # 將 request 的類型標註改為 HttpRequest | None
    def authenticate(
        self,
        request: HttpRequest | None,  # 修改這裡：允許為 None
        username: str | None = None,
        password: str | None = None,
        **kwargs: Any,
    ) -> User | None:

        if not username or not password:
            return None

        # 這裡的邏輯保持不變
        if "@" in username:
            user = User.objects.filter(email=username).first()
        else:
            user = User.objects.filter(user_id=username).first()

        if user and user.check_password(password) and self.user_can_authenticate(user):
            return user

        return None
