from django.contrib import admin

from devices.models import Device

# Register your models here.


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ("device_name", "owner", "device_type", "is_active", "is_online")
