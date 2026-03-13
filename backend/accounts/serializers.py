"""
查找時獲得的
```json
{
    "user_id": "carrot314",
    "username": "carrot314",
    "email": "carrot@example.com",
    "profile_picture": "/media/uploads/2026/03/my_avatar.png",
    "is_staff": true,
    "is_active": true,
    "permissions": [
        "accounts.view_user",
        "devices.add_device"
    ]
    // 注意：這裡絕對不會出現 profile_picture_id 和 password
}
```

更新時應該傳送的
```json
{
    "user_id": "carrot314",
    "email": "new_email@test.com",
    "password": "securepassword123",
    "profile_picture_id": 12
}
```

"""

from typing import Any

from drf_spectacular.utils import extend_schema_field
from filesmanage.models import ImageFile
from rest_framework import serializers

from accounts.models import User


class UserSerializer(serializers.ModelSerializer):
    # 確保與下方 get_ 方法名稱對應
    profile_picture: serializers.SerializerMethodField = (
        serializers.SerializerMethodField()
    )
    profile_picture_id = serializers.PrimaryKeyRelatedField(
        queryset=ImageFile.objects.all(),
        write_only=True,
        required=False,
        allow_null=True,
    )
    permissions: serializers.SerializerMethodField = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "user_id",
            "profile_picture",
            "profile_picture_id",
            "password",
            "is_staff",
            "permissions",
            "is_active",
        ]
        extra_kwargs = {
            "is_staff": {"read_only": True},
            "password": {"write_only": True},
        }

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        # 提取自定義標記
        create_and_update: bool = kwargs.pop("create_and_update", False)
        short_user_info: bool = kwargs.pop("short_user_info", False)
        super().__init__(*args, **kwargs)

        if create_and_update:
            self.fields.pop("profile_picture", None)
        if short_user_info:
            # self.fields.pop("is_staff", None)
            self.fields.pop("permissions", None)

    SENSITIVE_FIELDS: list[str] = ["is_staff", "is_active", "is_superuser", "password"]

    def create(self, validated_data: dict[str, Any]) -> User:
        # 1. 處理頭圖 (將 ID 轉為模型欄位名)
        profile_picture_id = validated_data.pop("profile_picture_id", None)
        if profile_picture_id:
            validated_data["profile_picture"] = profile_picture_id

        # 2. 處理 username 兼容性 (確保 AbstractUser 不報錯)
        if not validated_data.get("username"):
            validated_data["username"] = validated_data.get("user_id")

        return User.objects.create_user(**validated_data)

    def update(self, instance: User, validated_data: dict[str, Any]) -> User:
        password: str | None = validated_data.pop("password", None)
        if password:
            instance.set_password(password)

        # 處理 user_id (它是 PK，修改需謹慎)
        user_id: Any | None = validated_data.pop("user_id", None)
        if user_id:
            instance.user_id = user_id

        # 處理頭圖綁定 (這裡你的邏輯是對的，但要確保 profile_picture_id 是 ImageFile 對象)
        profile_picture_data = validated_data.pop("profile_picture_id", "NO_CHANGE")
        if profile_picture_data != "NO_CHANGE":
            instance.profile_picture = profile_picture_data

        # 更新其餘欄位
        for attr, value in validated_data.items():
            if attr not in self.SENSITIVE_FIELDS:
                setattr(instance, attr, value)

        instance.save()
        return instance

    @extend_schema_field(serializers.URLField(allow_null=True))
    def get_profile_picture(self, obj: User) -> str | None:  # 名稱修正
        if getattr(obj, "profile_picture", None) and hasattr(
            obj.profile_picture, "file"
        ):
            try:
                return obj.profile_picture.file.url
            except ValueError:  # 防止有資料庫記錄但實體檔案遺失的情況
                return None
        return None

    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_permissions(self, obj: User) -> list[str]:
        return list(obj.get_all_permissions())
