# pomodoros/docs.py
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
)
from rest_framework import status

from pomodoros.serializers import (
    PomodoroCreateSerializer,
    PomodoroListSerializer,
    PomodoroSerializer,
    TagSerializer,
)

# ──────────────────────────────────────────────
#  番茄鐘紀錄 CRUD 文件
# ──────────────────────────────────────────────


class PomodoroSchema:
    """番茄鐘紀錄 ViewSet 的 OpenAPI 文件定義。"""

    VIEW_OBJ = "番茄鐘紀錄"

    pomodoro_viewset_schema = extend_schema_view(
        list=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"查詢{VIEW_OBJ}列表",
            description=(
                "取得番茄鐘紀錄列表，支援分頁與多種過濾條件。\n\n"
                "### 說明：\n"
                "- **列表模式**下，`tags` 欄位會回傳標籤的**物件詳情**（ID 與名稱）。\n"
                "- 支援多種過濾參數。"
            ),
            parameters=[
                OpenApiParameter(
                    name="user",
                    type=str,
                    location=OpenApiParameter.QUERY,
                    description="依使用者 user_id 過濾",
                    required=False,
                ),
                OpenApiParameter(
                    name="device",
                    type=str,
                    location=OpenApiParameter.QUERY,
                    description="依裝置 ID 過濾",
                    required=False,
                ),
                OpenApiParameter(
                    name="is_completed",
                    type=bool,
                    location=OpenApiParameter.QUERY,
                    description="依完成狀態過濾",
                    required=False,
                ),
                OpenApiParameter(
                    name="start_time_after",
                    type=str,
                    location=OpenApiParameter.QUERY,
                    description="篩選開始時間 ≥ 指定日期（格式: YYYY-MM-DD）",
                    required=False,
                ),
                OpenApiParameter(
                    name="start_time_before",
                    type=str,
                    location=OpenApiParameter.QUERY,
                    description="篩選開始時間 ≤ 指定日期（格式: YYYY-MM-DD）",
                    required=False,
                ),
                OpenApiParameter(
                    name="tags",
                    type=str,
                    location=OpenApiParameter.QUERY,
                    description="依標籤名稱過濾，多個標籤以逗號分隔（OR 邏輯）",
                    required=False,
                ),
            ],
            responses={
                status.HTTP_200_OK: OpenApiResponse(
                    response=PomodoroListSerializer(many=True),
                    description="回傳番茄鐘紀錄列表",
                ),
            },
        ),
        retrieve=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"取得特定{VIEW_OBJ}詳情",
            description=(
                "依 ID 取得特定的詳細資訊。\n\n"
                "### 說明：\n"
                "- **詳情模式**下，`tags` 欄位回傳的是**標籤名稱列表**。"
            ),
            responses={
                status.HTTP_200_OK: OpenApiResponse(
                    response=PomodoroSerializer,
                    description="回傳番茄鐘紀錄詳細資訊",
                ),
                status.HTTP_404_NOT_FOUND: OpenApiResponse(
                    response=dict,
                    description="紀錄不存在",
                    examples=[
                        OpenApiExample(
                            name="查詢失敗",
                            value={"detail": "Not found."},
                        )
                    ],
                ),
            },
        ),
        create=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"新增{VIEW_OBJ}",
            description=(
                "新增一筆番茄鐘紀錄。\n\n"
                "### 欄位說明\n"
                "- `user`: 自動綁定為當前登入使用者。\n"
                "- `tags`: **標籤名稱列表** (例如 `['Python', 'Django']`)。"
                "若標籤名稱不存在，後端會自動建立並關聯。\n"
                "- `history`: 狀態變化歷程列表。每個項目包含 `time` (Unix timestamp), "
                "`change` (狀態索引變化 [from, to]), `msg`, `note`。\n"
                "- `is_completed`: 標記此番茄鐘是否成功完成。"
            ),
            request=PomodoroCreateSerializer,
            responses={
                status.HTTP_201_CREATED: OpenApiResponse(
                    response=PomodoroSerializer,
                    description="紀錄建立成功",
                ),
                status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                    response=dict,
                    description="資料驗證失敗",
                ),
            },
            examples=[
                OpenApiExample(
                    name="新增完成的番茄鐘並自動建立標籤",
                    value={
                        "device": "esp32-001",
                        "start_time": "2026-03-19T08:00:00+08:00",
                        "end_time": "2026-03-19T08:25:00+08:00",
                        "history": [
                            {
                                "time": 1710892800.0,
                                "change": [0, 1],
                                "msg": "Start working",
                                "note": "Focus mode"
                            },
                            {
                                "time": 1710894300.0,
                                "change": [1, 2],
                                "msg": "Finish working",
                                "note": "Well done"
                            }
                        ],
                        "tags": ["django", "python", "IOT"],
                        "summary": "開發番茄鐘後端功能",
                        "is_completed": True,
                    },
                    request_only=True,
                ),
            ],
        ),
        update=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"完整更新{VIEW_OBJ}",
            description=(
                "使用 PUT 完整更新指定番茄鐘紀錄。\n\n"
                "- 支援透過 `tags` 名稱列表更新標籤，若標籤不存在會自動建立。"
            ),
            request=PomodoroSerializer,
            responses={
                status.HTTP_200_OK: OpenApiResponse(
                    response=PomodoroSerializer,
                    description="更新成功，回傳更新後的紀錄",
                ),
                status.HTTP_404_NOT_FOUND: OpenApiResponse(
                    response=dict,
                    description="紀錄不存在",
                ),
            },
        ),
        partial_update=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"部分更新{VIEW_OBJ}",
            description="使用 PATCH 只更新指定欄位 (如 summary 或 is_completed)。",
            request=PomodoroSerializer,
            responses={
                status.HTTP_200_OK: OpenApiResponse(
                    response=PomodoroSerializer,
                    description="部分更新成功",
                ),
            },
        ),
        destroy=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"刪除{VIEW_OBJ}",
            description="刪除指定的番茄鐘紀錄（硬刪除）。",
            responses={
                status.HTTP_204_NO_CONTENT: OpenApiResponse(
                    response=None,
                    description="刪除成功",
                ),
            },
        ),
    )


# ──────────────────────────────────────────────
#  標籤 CRUD 文件
# ──────────────────────────────────────────────


class TagSchema:
    """標籤管理的 OpenAPI 文件定義。"""

    VIEW_OBJ = "標籤"

    tag_viewset_schema = extend_schema_view(
        list=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"查詢{VIEW_OBJ}列表",
            description="取得所有已建立的標籤名稱與 ID。",
            responses={status.HTTP_200_OK: TagSerializer(many=True)},
        ),
        retrieve=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"取得特定{VIEW_OBJ}詳情",
            responses={status.HTTP_200_OK: TagSerializer},
        ),
        create=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"新增{VIEW_OBJ}",
            description="手動建立新的標籤。注意：在建立番茄鐘紀錄時，若傳入新標籤也會自動建立。",
            request=TagSerializer,
            responses={status.HTTP_201_CREATED: TagSerializer},
        ),
        update=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"更新{VIEW_OBJ}",
            request=TagSerializer,
            responses={status.HTTP_200_OK: TagSerializer},
        ),
        partial_update=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"部分更新{VIEW_OBJ}",
            request=TagSerializer,
            responses={status.HTTP_200_OK: TagSerializer},
        ),
        destroy=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"刪除{VIEW_OBJ}",
            description="刪除標籤。注意：這不會刪除已關聯該標籤的番茄鐘紀錄，但會解除關聯。",
            responses={status.HTTP_204_NO_CONTENT: None},
        ),
    )

