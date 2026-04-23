from django.contrib import admin

from .models import Pomodoro, Tag, TagCooccurrence


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(Pomodoro)
class PomodoroAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "device",
        "start_time",
        "end_time",
        "is_completed",
    )
    list_filter = ("is_completed", "start_time", "user", "device")
    search_fields = ("user__username", "device__id", "summary")
    filter_horizontal = ("tags",)
    readonly_fields = ("start_time",)

@admin.register(TagCooccurrence)
class TagCooccurrenceAdmin(admin.ModelAdmin):
    list_display = ("tag_a", "tag_b", "count")
    list_filter = ("tag_a", "tag_b")
    search_fields = ("tag_a__name", "tag_b__name")