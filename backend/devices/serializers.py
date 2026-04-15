# devices/serializers.py
from typing import Any

from rest_framework import serializers

from devices.models import Device


class DeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Device
        fields = [
            "id",
            "device_name",
            "device_type",
            "owner",
            "is_active",
            "is_online",
            "last_seen",
        ]
        # 設定唯讀：前端 POST 時傳入這兩個欄位會被忽略，只在 GET 時顯示
        read_only_fields = ["id", "owner", "is_online", "last_seen"]


class DeviceRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Device
        fields = [
            "id",
            "device_name",
            "device_type",
            "owner",
            "key",
            "is_active",
            "is_online",
            "last_seen",
        ]
        # 設定唯讀：前端 POST 時傳入這兩個欄位會被忽略，只在 GET 時顯示
        read_only_fields = ["owner", "key", "is_online", "last_seen"]

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)

        # 3. 透過 DRF 預設傳遞的 context 取得當前的 HTTP Request
        request = self.context.get("request")

        # 確保 request 存在 (因為在 Django Shell 或測試環境下，可能沒有 request)
        if request:
            # 只有在 POST (新增) 時維持可寫。如果是 PUT, PATCH (更新) 或 GET，則改回唯讀
            if request.method != "POST":
                self.fields["id"].read_only = True
                self.fields.pop("key", None)
