"""番茄鐘序列化器模組

提供 Tag 與 Pomodoro 的序列化器，
包含列表展示、新增、更新等操作的不同序列化器。
"""

from typing import Any

from django.db.models.manager import Manager
from rest_framework import serializers

from .history_utils import clean_history, compute_stats, reverse_clean_history
from .models import Pomodoro, Tag, TagCooccurrence


class TagSerializer(serializers.ModelSerializer):
    """標籤序列化器"""

    class Meta:
        model = Tag
        fields = ["id", "name"]


class TagCooccurrenceItemSerializer(serializers.Serializer):
    """單筆標籤共現資訊序列化器

    用於 TagStatsSerializer 的 top_cooccurrences 欄位，
    描述與目標標籤共同出現的另一個標籤及其共現次數。
    """

    tag_id = serializers.IntegerField(help_text="共現標籤的 ID")
    tag_name = serializers.CharField(help_text="共現標籤的名稱")
    count = serializers.IntegerField(help_text="共現次數")


class TagStatsSerializer(serializers.ModelSerializer):
    """標籤統計序列化器

    在 TagSerializer 基礎上附加：
    - occurrence_count: 此標籤出現在多少個番茄鐘中
    - top_cooccurrences: 與此標籤共現次數最多的前 10 個標籤

    為避免 N+1 查詢，View 層須預先將共現資料以 dict 形式
    注入 serializer context 的 ``cooccurrence_map`` 鍵中。

    context 格式::

        {
            "cooccurrence_map": {
                tag_id: [
                    {"tag_id": int, "tag_name": str, "count": int},
                    ...  # 最多 10 筆，已依 count 降冪排序
                ]
            }
        }
    """

    occurrence_count = serializers.IntegerField(
        read_only=True,
        help_text="此標籤出現在多少個番茄鐘中（含未完成）",
    )
    completed_count = serializers.IntegerField(
        read_only=True,
        help_text="此標籤出現在多少個已完成（is_completed=True）的番茄鐘中",
    )
    top_cooccurrences = serializers.SerializerMethodField(
        help_text="共現次數最多的前 10 個標籤",
    )

    class Meta:
        model = Tag
        fields = ["id", "name", "occurrence_count", "completed_count", "top_cooccurrences"]

    def get_top_cooccurrences(self, obj: Tag) -> list[dict[str, Any]]:
        """從 context 的 cooccurrence_map 中取出此標籤的前 10 共現資料。

        Args:
            obj (Tag): 當前標籤實例。

        Returns:
            list[dict[str, Any]]: 共現標籤資訊列表，最多 10 筆。
        """
        cooccurrence_map: dict[int, list[dict[str, Any]]] = self.context.get(
            "cooccurrence_map", {}
        )
        return cooccurrence_map.get(obj.pk, [])  # type: ignore[return-value]


class PomodoroHistorySerializer(serializers.Serializer):
    """番茄鐘歷史紀錄項目的序列化器

    處理 history JSON 欄位內的單一項目結構驗證。
    """

    time = serializers.FloatField(help_text="Unix 時間戳")
    change = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=2,
        max_length=2,
        help_text="狀態變化 [from, to]，整數格式",
    )
    msg = serializers.CharField(allow_null=True, required=False, default=None)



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
            "end_reason",
        ]
        read_only_fields = [
            "id",
            "user",
            "start_time",
        ]

    def to_internal_value(self, data: dict[str, Any]) -> dict[str, Any]:  # type: ignore[override]
        """覆寫輸入解析，支援語義化時間段格式與原始格式的 history 輸入。

        前端可直接將 GET 取得的資料原地修改後送回，無需手動轉換格式。

        支援三種輸入格式（自動識別）：
        1. 新時間段格式（API 輸出格式）：含 ``start_time`` + ``state`` 欄位
        2. 舊語義格式：含 ``time``（ISO 字串）+ ``change``（字串狀態）
        3. 原始格式：含 ``time``（float）+ ``change``（整數）→ 直接透傳
        以上均由 ``reverse_clean_history`` 處理。

        忽略的只讀欄位：``stats``、``duration``、``end_time``、``action_name``。

        Args:
            data (dict[str, Any]): 原始輸入資料。

        Returns:
            dict[str, Any]: 轉換後的資料。
        """
        # 剖除只讀計算欄位（stats），避免驗證失敗
        data = {k: v for k, v in data.items() if k != "stats"}

        # tags：若前端回傳的是物件列表（含 id/name），提取 name 字串
        if "tags" in data and isinstance(data["tags"], list) and data["tags"]:
            first_tag = data["tags"][0]
            if isinstance(first_tag, dict) and "name" in first_tag:
                data = {**data, "tags": [t["name"] for t in data["tags"]]}

        # 如果輸入的 history 需要轉換，呼叫 reverse_clean_history
        if "history" in data and isinstance(data["history"], list) and data["history"]:
            first = data["history"][0]
            # 偵測是否為語義化格式：
            #   新格式 → start_time + state
            #   舊語義格式 → time 為 ISO 字串，或 change 含字串狀態
            is_semantic = (
                "start_time" in first
                or isinstance(first.get("time"), str)
                or (first.get("change") and isinstance(first["change"][0], str))
            )
            if is_semantic:
                data = {**data, "history": reverse_clean_history(data["history"])}

        return super().to_internal_value(data)

    def to_representation(self, instance: Pomodoro) -> dict[str, Any]:  # type: ignore[override]
        """覆寫輸出格式，對 history 進行語義化清洗並附加統計資訊。

        讀取時將 history 的原始格式（整數狀態、Unix 時間戳、msg 字串）
        轉換為語義化的扁平格式，並附加 stats 統計區塊。

        Args:
            instance (Pomodoro): 番茄鐘模型實例。

        Returns:
            dict[str, Any]: 清洗後的序列化資料，包含語義化 history 與 stats 統計。
        """
        data = super().to_representation(instance)
        raw_history: list[dict[str, Any]] = instance.history or []
        data["history"] = clean_history(raw_history)
        data["stats"] = compute_stats(raw_history)
        return data

    def update(self, instance: Pomodoro, validated_data: dict[str, Any]) -> Pomodoro:
        """更新番茄鐘紀錄，支援 tags 名稱列表的關聯處理，並在完成狀態切換時觸發統計。

        Args:
            instance (Pomodoro): 欲更新的番茄鐘實例。
            validated_data (dict[str, Any]): 經驗證後的資料。

        Returns:
            Pomodoro: 更新後的番茄鐘實例。
        """
        was_completed = instance.is_completed
        tag_names = validated_data.pop("tags", None)  # 使用 None 判斷是否有傳入
        instance = super().update(instance, validated_data)
        
        if tag_names is not None:
            _process_tags(instance, tag_names)
            
        # 若狀態從 False 變更為 True，則累加該番茄鐘生涯統計
        if instance.is_completed and not was_completed:
            from .services import update_user_stats
            stats = compute_stats(instance.history or [])
            # user_id 是 FK attname，直接回傳字串就是 User PK，不需走關聯查詢
            update_user_stats(instance.user_id, stats["focus_minutes"])  # type: ignore[attr-defined]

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
            "end_reason",
        ]
        read_only_fields = ["user"]

    def create(self, validated_data: dict[str, Any]) -> Pomodoro:
        """建立番茄鐘紀錄，並處理 tags 關聯。若直接建立已完成紀錄，則觸發統計。

        Args:
            validated_data (dict[str, Any]): 經驗證後的資料。

        Returns:
            Pomodoro: 新建立的番茄鐘實例。
        """
        tag_names = validated_data.pop("tags", [])
        pomodoro = Pomodoro.objects.create(**validated_data)
        _process_tags(pomodoro, tag_names)
        
        # 若一建立就是完成狀態（如設備補上傳），直接累加生涯統計
        if pomodoro.is_completed:
            from .services import update_user_stats
            stats = compute_stats(pomodoro.history or [])
            # user_id 是 FK attname，直接回傳字串就是 User PK，不需走關聯查詢
            update_user_stats(pomodoro.user_id, stats["focus_minutes"])  # type: ignore[attr-defined]

        return pomodoro


# 輔助函數


def _process_tags(instance: Pomodoro, tag_names: list[str]) -> None:
    """處理標籤名稱列表，自動建立不存在的標籤並關聯至番茄鐘。

    關聯完成後會自動更新 TagCooccurrence 共現計數表，
    記錄這批標籤兩兩之間的共現關係。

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

    # 若有兩個以上標籤，自動更新共現計數
    if len(tag_objects) >= 2:
        TagCooccurrence.record_cooccurrence(tag_objects)
