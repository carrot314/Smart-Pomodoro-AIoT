import django_filters

from .models import Pomodoro, Tag


class TagFilter(django_filters.FilterSet):
    """標籤過濾器"""

    name = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Tag
        fields = ["name"]


class PomodoroFilter(django_filters.FilterSet):
    """番茄鐘紀錄過濾器"""

    start_time_after = django_filters.DateFilter(field_name="start_time", lookup_expr="date__gte")
    start_time_before = django_filters.DateFilter(field_name="start_time", lookup_expr="date__lte")
    user = django_filters.CharFilter(field_name="user_id")
    device = django_filters.CharFilter(field_name="device_id")
    camera = django_filters.CharFilter(field_name="camera_id")
    tags = django_filters.ModelMultipleChoiceFilter(
        field_name="tags__name",
        to_field_name="name",
        queryset=Tag.objects.all(),
        conjoined=False,  # 多個 tag 時為 OR ，若需要 AND 可以設為 True
    )

    class Meta:
        model = Pomodoro
        fields = ["user", "device", "camera", "is_completed"]
