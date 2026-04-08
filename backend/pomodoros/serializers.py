"""番茄鐘序列化器模組

提供 Tag 與 Pomodoro 的序列化器，
包含列表展示、新增、更新等操作的不同序列化器。
"""

from typing import Any

from django.db.models.manager import Manager
from rest_framework import serializers

from .models import Pomodoro, Tag


class TagSerializer(serializers.ModelSerializer):
    """標籤序列化器"""

    class Meta:
        model = Tag
        fields = ["id", "name"]


class PomodoroHistorySerializer(serializers.Serializer):
    """番茄鐘歷史紀錄項目的序列化器

    處理 history JSON 欄位內的單一項目結構驗證。
    """

    time = serializers.FloatField(help_text="Unix 時間戳")
    change = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=2,
        max_length=2,
        help_text="狀態變化 [from, to]",
    )
    msg = serializers.CharField(allow_null=True, required=False, default=None)
    note = serializers.CharField(max_length=255, allow_null=True, required=False, default=None)


class TagNameListField(serializers.ListField):
    """標籤名稱列表自訂欄位

    寫入時接受字串列表 (如 ["Python", "Django"])，
    讀取時自動將 ManyRelatedManager 轉為名稱字串列表。
    """

    child = serializers.CharField(max_length=50)

    def to_representation(self, data: list[str] | Manager) -> list[dict[str, Any]]:  # type: ignore[override]
        """將資料序列化為輸出格式（由後端傳向前端）。

        將 ManyRelatedManager 或字串列表轉換為包含 id 與 name 的物件列表。

        Args:
            data: ManyRelatedManager (從模型讀取時) 或字串列表。

        Returns:
            list[dict[str, Any]]: 標籤物件列表，例如 [{"id": 1, "name": "Python"}]。
        """
        if isinstance(data, Manager):
            tag_query = data.all()
        else:
            # 如果是剛建立完傳入的名稱列表，則查出對應物件以取得 ID
            tag_query = Tag.objects.filter(name__in=data)

        # DRF 的 .data 返回 ReturnList 或 ReturnDict，
        # 這裡 many=True 會返回 ReturnList (list 子類)。
        # 為了消除靜態型別檢查警告（ReturnList | ReturnDict 與 list[Any] 不相容），
        # 將其轉換為標準 list。
        return list(TagSerializer(tag_query, many=True).data)  # type: ignore[arg-type]


class PomodoroSerializer(serializers.ModelSerializer):
    """番茄鐘紀錄序列化器（讀取 / 更新用）

    讀取時 tags 呈現為名稱字串列表，
    寫入（update）時接受名稱字串列表並自動建立或關聯。
    """

    tags = TagNameListField(
        required=False,
        help_text="傳入標籤名稱列表，例如 ['Python', 'Django']",
    )
    history = PomodoroHistorySerializer(many=True)

    class Meta:
        model = Pomodoro
        fields = [
            "id",
            "user",
            "device",
            "camera",
            "start_time",
            "end_time",
            "history",
            "tags",
            "summary",
            "is_completed",
        ]
        read_only_fields = [
            "id",
            "user",
            "start_time",
            # "end_time",
            # "history",
            # "is_completed",
        ]

    def update(self, instance: Pomodoro, validated_data: dict[str, Any]) -> Pomodoro:
        """更新番茄鐘紀錄，支援 tags 名稱列表的關聯處理。

        Args:
            instance (Pomodoro): 欲更新的番茄鐘實例。
            validated_data (dict[str, Any]): 經驗證後的資料。

        Returns:
            Pomodoro: 更新後的番茄鐘實例。
        """
        tag_names = validated_data.pop("tags", None)  # 使用 None 判斷是否有傳入
        instance = super().update(instance, validated_data)
        if tag_names is not None:
            _process_tags(instance, tag_names)
        return instance


class PomodoroListSerializer(serializers.ModelSerializer):
    """番茄鐘紀錄列表序列化器

    用於列表查詢，tags 欄位以物件陣列呈現（含 id 與 name）。
    """

    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Pomodoro
        fields = [
            "id",
            "user",
            "device",
            "camera",
            "start_time",
            "end_time",
            "tags",
            "is_completed",
        ]
        read_only_fields = [
            "id",
            "user",
            "start_time",
            "end_time",
            "is_completed",
        ]


class PomodoroCreateSerializer(serializers.ModelSerializer):
    """番茄鐘紀錄建立序列化器

    用於 POST 建立新的番茄鐘紀錄，支援同時傳入標籤名稱列表，
    若標籤不存在會自動建立。
    """

    tags = TagNameListField(
        required=False,
        help_text="傳入標籤名稱列表，例如 ['Python', 'Django']",
    )
    history = PomodoroHistorySerializer(many=True)

    class Meta:
        model = Pomodoro
        fields = [
            "id",
            "user",
            "device",
            "camera",
            "start_time",
            "end_time",
            "history",
            "tags",
            "summary",
            "is_completed",
        ]
        read_only_fields = ["user"]

    def create(self, validated_data: dict[str, Any]) -> Pomodoro:
        """建立番茄鐘紀錄，並處理 tags 關聯。

        Args:
            validated_data (dict[str, Any]): 經驗證後的資料。

        Returns:
            Pomodoro: 新建立的番茄鐘實例。
        """
        tag_names = validated_data.pop("tags", [])
        pomodoro = Pomodoro.objects.create(**validated_data)
        _process_tags(pomodoro, tag_names)
        return pomodoro


# 輔助函數


def _process_tags(instance: Pomodoro, tag_names: list[str]) -> None:
    """處理標籤名稱列表，自動建立不存在的標籤並關聯至番茄鐘。

    Args:
        instance (Pomodoro): 番茄鐘模型實例。
        tag_names (list[str]): 標籤名稱列表。
    """
    tag_objects = []
    for name in tag_names:
        name = name.strip()
        if name:
            tag, _ = Tag.objects.get_or_create(name=name)
            tag_objects.append(tag)
    instance.tags.set(tag_objects)
