# devices/filters.py
import django_filters

from devices.models import Device


class DeviceFilter(django_filters.FilterSet):
    device_id = django_filters.CharFilter(lookup_expr="icontains")
    device_name = django_filters.CharFilter(lookup_expr="icontains")
    device_type = django_filters.CharFilter(lookup_expr="icontains")
    owner = django_filters.CharFilter(lookup_expr="icontains")
    is_active = django_filters.BooleanFilter()
    is_online = django_filters.BooleanFilter()

    class Meta:
        model = Device
        fields = [
            "device_id",
            "device_name",
            "device_type",
            "owner",
            "is_active",
            "is_online",
        ]
