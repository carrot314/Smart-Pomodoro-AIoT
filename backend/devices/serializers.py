# devices/serializers.py
from rest_framework import serializers

from devices.models import Device


class DeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Device
        fields = ["id", "device_name", "device_type", "owner", "is_active"]
        # 設定唯讀：前端 POST 時傳入這兩個欄位會被忽略，只在 GET 時顯示
        read_only_fields = ["id", "owner"]
