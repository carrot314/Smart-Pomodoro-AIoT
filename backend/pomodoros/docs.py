# pomodoros/docs.py
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
    inline_serializer,
)
from rest_framework import serializers, status

from pomodoros.serializers import (
    PomodoroCreateSerializer,
    PomodoroListSerializer,
    PomodoroSerializer,
    TagSerializer,
    TagStatsSerializer,
)

# ──────────────────────────────────────────────
#  番茄鐘紀錄 CRUD 文件
# ──────────────────────────────────────────────


class PomodoroSchema:
    """番茄鐘紀錄 ViewSet 的 OpenAPI 文件定義。"""

    VIEW_OBJ = "番茄鐘紀錄"

    # ── history 項目：API 輸出格式（語義化時間段） ─────────────
    _history_segment_item = inline_serializer(
        name="HistorySegmentItem",
        fields={
            "start_time": serializers.CharField(
                help_text="進入此狀態的時間（ISO 8601, UTC+8）"
            ),
            "end_time": serializers.CharField(
                allow_null=True,
                help_text="離開此狀態的時間（ISO 8601），最後一筆為 null",
            ),
            "state": serializers.ChoiceField(
                choices=["IDLE", "WORK", "PAUSE", "LEARNING", "REST"],
                help_text="此時間段的狀態名稱",
            ),
            "duration": serializers.FloatField(
                allow_null=True,
                help_text="此段持續分鐘，最後一筆為 null",
            ),
            "action_code": serializers.IntegerField(
                allow_null=True,
                help_text="觸發此段結束的操作代號（唯讀）：100=用戶備注, 101=停止, 102=暫停, 103=恢復, "
                          "201=無人臉, 202=睡著, 203=哈欠, 204=AI恢復",
            ),
            "action_name": serializers.CharField(
                allow_null=True,
                help_text="代號說明（由查表自動生成，值為唯讀）",
            ),
            "note": serializers.CharField(
                allow_null=True,
                help_text="用戶自訂備注（可修改），儲存於 msg 的 [code]note 格式中",
            ),
        },
    )

    # ── 完整的 GET 回傳 Schema (反映 to_representation 的實際輸出) ──────
    _pomodoro_response_schema = inline_serializer(
        name="PomodoroResponse",
        fields={
            "id": serializers.IntegerField(read_only=True),
            "user": serializers.CharField(read_only=True),
            "device": serializers.CharField(allow_null=True),
            "camera": serializers.CharField(allow_null=True),
            "start_time": serializers.DateTimeField(read_only=True),
            "end_time": serializers.DateTimeField(allow_null=True),
            "history": serializers.ListField(
                child=inline_serializer(
                    name="HistorySegmentItem",
                    fields={
                        "start_time": serializers.CharField(
                            help_text="進入此狀態的時間（ISO 8601, UTC+8）"
                        ),
                        "end_time": serializers.CharField(
                            allow_null=True,
                            help_text="離開此狀態的時間，最後一筆為 null",
                        ),
                        "state": serializers.ChoiceField(
                            choices=["IDLE", "WORK", "PAUSE", "LEARNING", "REST"],
                        ),
                        "duration": serializers.FloatField(allow_null=True),
                        "action_code": serializers.IntegerField(allow_null=True),
                        "action_name": serializers.CharField(allow_null=True),
                        "note": serializers.CharField(allow_null=True),
                    },
                ),
                help_text="語義化時間段列表，每筆代表一個完整時間段",
            ),
            "tags": serializers.ListField(
                child=serializers.CharField(),
                help_text="標籤名稱列表",
            ),
            "summary": serializers.CharField(allow_null=True),
            "is_completed": serializers.BooleanField(),
            "end_reason": serializers.ChoiceField(
                choices=["IN_PROGRESS", "COMPLETED", "USER_STOP", "DISCONNECTED"],
                help_text=(
                    "結束原因：IN_PROGRESS=進行中, COMPLETED=正常完成, "
                    "USER_STOP=用戶停止, DISCONNECTED=斷線"
                ),
            ),
            "stats": inline_serializer(
                name="PomodoroStats",
                fields={
                    "focus_minutes": serializers.FloatField(
                        help_text="累計專注分鐘（WORK 狀態時長）"
                    ),
                    "ai_pause_count": serializers.IntegerField(
                        help_text="AI 自動暫停次數（代號 201~203）"
                    ),
                    "user_pause_count": serializers.IntegerField(
                        help_text="用戶手動暫停次數（代號 102）"
                    ),
                },
                help_text="該番茄鐘的說明文字",
            ),
        },
    )

    # ── PUT/PATCH 請求 Schema（history 接受語義化格式回傳） ───────────
    _pomodoro_patch_schema = inline_serializer(
        name="PomodoroRequest",
        fields={
            "device": serializers.CharField(allow_null=True, required=False),
            "camera": serializers.CharField(allow_null=True, required=False),
            "end_time": serializers.DateTimeField(allow_null=True, required=False),
            "history": serializers.ListField(
                required=False,
                child=inline_serializer(
                    name="HistoryRequestItem",
                    fields={
                        "start_time": serializers.CharField(
                            help_text="進入此狀態的時間（ISO 8601）",
                        ),
                        "end_time": serializers.CharField(
                            allow_null=True,
                            required=False,
                            help_text="最後一筆為 null",
                        ),
                        "state": serializers.ChoiceField(
                            choices=["IDLE", "WORK", "PAUSE", "LEARNING", "REST"],
                        ),
                        "action_code": serializers.IntegerField(
                            allow_null=True, required=False,
                            help_text="唯讀，將被忽略",
                        ),
                        "action_name": serializers.CharField(
                            allow_null=True, required=False,
                            help_text="唯讀，將被忽略",
                        ),
                        "note": serializers.CharField(
                            allow_null=True, required=False,
                            help_text="用戶備注，可修改並寘入 msg",
                        ),
                        "duration": serializers.FloatField(
                            allow_null=True, required=False,
                            help_text="唯讀，將被忽略",
                        ),
                    },
                ),
                help_text=(
                    "接受前端直接回傳 GET 的語義化格式（start_time + state），"
                    "後端自動還原為 DB 格式。"
                    "action_code/action_name/duration 為唯讀欄位，更新時將被忽略。"
                ),
            ),
            "tags": serializers.ListField(
                child=serializers.CharField(),
                required=False,
                help_text="標籤名稱列表，也接受 [{id, name}] 物件列表（自動提取 name）",
            ),
            "summary": serializers.CharField(allow_null=True, required=False),
            "is_completed": serializers.BooleanField(required=False),
            "end_reason": serializers.ChoiceField(
                choices=["IN_PROGRESS", "COMPLETED", "USER_STOP", "DISCONNECTED"],
                required=False,
            ),
        },
    )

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
                    name="camera",
                    type=str,
                    location=OpenApiParameter.QUERY,
                    description="依攝影機 ID 過濾",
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
                "### history 輸出格式\n"
                "每筆 history 代表一個完整時間段，欄位包含\n"
                "- `start_time` / `end_time`：進入與離開此狀態的時間（UTC+8 ISO 8601）\n"
                "- `state`：狀態名稱（IDLE / WORK / PAUSE / LEARNING / REST）\n"
                "- `duration`：此段持續分鐘，最後一筆為 null\n"
                "- `action_code` / `action_name`：操作代號與說明（唯讀）\n"
                "- `note`：用戶備注（可 PATCH 修改）\n\n"
                "### tags 輸出格式\n"
                "**詳情模式**下，`tags` 欄位回傳的是**標籤名稱列表**。"
            ),
            responses={
                status.HTTP_200_OK: OpenApiResponse(
                    response=_pomodoro_response_schema,
                    description="回傳番茄鐘紀錄詳細資訊（history 為語義化時間段格式）",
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
                "- `history`: 狀態變化歷程，每筆格式為 `{time, change, msg}`。\n"
                "  - `time`: Unix 時間戳 (float)\n"
                "  - `change`: 狀態轉換 `[from, to]`，整數值對應 PomodoroState\n"
                "  - `msg`: 操作資訊，格式為 `[代號]用戶備注`，可為 null\n\n"
                "### 操作代號 (ActionCode) 對照\n"
                "| 代號 | 說明 |\n"
                "|:---:|:---|\n"
                "| 100 | 用戶備注（無特定動作，僅記錄備注）|\n"
                "| 101 | 用戶主動停止 |\n"
                "| 102 | 用戶主動暫停 |\n"
                "| 103 | 用戶主動恢復 |\n"
                "| 201 | AI 偵測無人臉 |\n"
                "| 202 | AI 偵測睡著 |\n"
                "| 203 | AI 偵測打哈欠 |\n"
                "| 204 | AI 偵測使用者回來自動恢復 |\n\n"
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
                        "camera": "cam-001",
                        "start_time": "2026-03-19T08:00:00+08:00",
                        "end_time": "2026-03-19T08:25:00+08:00",
                        "history": [
                            {
                                "time": 1710892800.0,
                                "change": [0, 2],
                                "msg": None,
                            },
                            {
                                "time": 1710893400.0,
                                "change": [2, 1],
                                "msg": "[102]午後很睏",
                            },
                            {
                                "time": 1710894300.0,
                                "change": [1, 0],
                                "msg": "[101]",
                            },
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
                "### history 輸入說明\n"
                "可直接將 GET 取得的語義化 history 原地修改後传回，後端自動識別格式。\n"
                "- `action_code` / `action_name` / `duration` 為唯讀，將被忽略\n"
                "- `note` 可修改，將寘入 msg 的 [code]note 格式\n\n"
                "### tags 說明\n"
                "支援透過 `tags` 名稱列表更新標籤，"
                "若標籤不存在會自動建立。也接受 GET 取得的 [{id, name}] 物件列表格式。"
            ),
            request=_pomodoro_patch_schema,
            responses={
                status.HTTP_200_OK: OpenApiResponse(
                    response=_pomodoro_response_schema,
                    description="更新成功，回傳更新後的紀錄",
                ),
                status.HTTP_404_NOT_FOUND: OpenApiResponse(
                    response=dict,
                    description="紀錄不存在",
                ),
            },
            examples=[
                OpenApiExample(
                    name="PATCH - 修改 history 中的 note",
                    description="前端取得 GET 資料後，只修改 note 欄位後回傳",
                    value={
                        "history": [
                            {
                                "start_time": "2026-04-16T10:00:00+08:00",
                                "end_time": "2026-04-16T10:30:00+08:00",
                                "state": "WORK",
                                "duration": 30.0,
                                "action_code": 102,
                                "action_name": "用戶主動暫停",
                                "note": "小改了一下備注",
                            },
                            {
                                "start_time": "2026-04-16T10:30:00+08:00",
                                "end_time": None,
                                "state": "PAUSE",
                                "duration": None,
                                "action_code": None,
                                "action_name": None,
                                "note": None,
                            },
                        ]
                    },
                    request_only=True,
                ),
            ],
        ),
        partial_update=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"部分更新{VIEW_OBJ}",
            description=(
                "使用 PATCH 只更新指定欄位。\n\n"
                "### 常見用途\n"
                "- 只更新 `summary` 或 `is_completed`\n"
                "- 修改 history 中特定筆的 `note`\n\n"
                "history/tags 輸入規則與 PUT 相同。"
            ),
            request=_pomodoro_patch_schema,
            responses={
                status.HTTP_200_OK: OpenApiResponse(
                    response=_pomodoro_response_schema,
                    description="部分更新成功，回傳完整紀錄",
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

    summary_schema = extend_schema(
        tags=[VIEW_OBJ],
        summary="取得指定時間區間的統計摘要",
        description=(
            "根據 `start_date` 與 `end_date` 查詢區間內的專注時間總計與完成番茄鐘個數。\n\n"
            "若未傳入日期參數，預設以**今天**為區間。前端可依「日/週/月」自行組合日期範圍。"
        ),
        parameters=[
            OpenApiParameter(
                "start_date", type=str, location=OpenApiParameter.QUERY,
                description="起始日期 (YYYY-MM-DD)，預設今天", required=False,
            ),
            OpenApiParameter(
                "end_date", type=str, location=OpenApiParameter.QUERY,
                description="結束日期 (YYYY-MM-DD)，預設今天", required=False,
            ),
        ],
        responses={
            status.HTTP_200_OK: inline_serializer(
                name="PomodoroSummary",
                fields={
                    "focus_minutes": serializers.FloatField(
                        help_text="區間內所有番茄鐘的累計專注分鐘數"
                    ),
                    "completed_count": serializers.IntegerField(
                        help_text="區間內 is_completed=True 的番茄鐘個數"
                    ),
                },
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                response=dict, description="日期格式錯誤"
            ),
        },
    )

    streak_schema = extend_schema(
        tags=[VIEW_OBJ],
        summary="取得生涯統計（總時長、連續天數、歷史最高）",
        description=(
            "直接讀取 `User` 資料表中維護的生涯統計欄位，不需重新掃描全部番茄鐘，速度極快。\n\n"
            "**current_streak 即時修正**：若上次完成日期已超過昨天，回傳時自動歸零，"
            "確保前端始終讀到正確的連續天數，而不需要排程。"
        ),
        responses={
            status.HTTP_200_OK: inline_serializer(
                name="PomodoroStreak",
                fields={
                    "total_focus_minutes": serializers.FloatField(
                        help_text="全部生涯累計專注分鐘數"
                    ),
                    "current_streak": serializers.IntegerField(
                        help_text="目前連續有完成番茄鐘的天數（昨天斷鏈則為 0）"
                    ),
                    "longest_streak": serializers.IntegerField(
                        help_text="歷史連續完成最高紀錄（天數）"
                    ),
                },
            ),
        },
    )

    heatmap_schema = extend_schema(
        tags=[VIEW_OBJ],
        summary="取得指定月份每日專注時間列表",
        description=(
            "回傳指定年月內**每一天**的專注分鐘數列表（單純的數字陣列），"
            "供前端直接繪製熱力圖或長條圖，無需自行補零。\n\n"
            "陣列長度即為當月天數，索引 `i` 對應當月 `i+1` 號的專注時間。"
        ),
        parameters=[
            OpenApiParameter(
                "year", type=int, location=OpenApiParameter.QUERY,
                description="年份，預設當年", required=False,
            ),
            OpenApiParameter(
                "month", type=int, location=OpenApiParameter.QUERY,
                description="月份（1~12），預設當月", required=False,
            ),
        ],
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response={"type": "array", "items": {"type": "number", "format": "float"}},
                description="當月每日專注時間列表（浮點數）",
                examples=[
                    OpenApiExample(
                        name="2026 年 4 月的每日分佈",
                        value=[55.0, 0.0, 110.5, 0.0, 0.0, 25.0],
                        response_only=True,
                    )
                ],
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                response=dict, description="year/month 格式錯誤"
            ),
        },
    )

    rebuild_stats_schema = extend_schema(
        tags=[VIEW_OBJ],
        summary="手動重算生涯統計（從過往資料回溯）",
        description=(
            "從零掃描該使用者所有 `is_completed=True` 的番茄鐘，\n"
            "重新計算並寫回 `total_focus_minutes`、`current_streak`、"
            "`longest_streak` 與 `last_completed_date`。\n\n"
            "適用於資料更新後手動修正統計偏差的情況，一般使用者不需主動呼叫。"
        ),
        request=None,
        responses={
            status.HTTP_200_OK: inline_serializer(
                name="PomodoroRebuildStats",
                fields={
                    "total_focus_minutes": serializers.FloatField(
                        help_text="重算後的總專注分鐘"
                    ),
                    "current_streak": serializers.IntegerField(
                        help_text="目前連續完成天數"
                    ),
                    "longest_streak": serializers.IntegerField(
                        help_text="歷史最高連續天數"
                    ),
                    "last_completed_date": serializers.CharField(
                        allow_null=True,
                        help_text="最後一筆完成番茄鐘的日期 (YYYY-MM-DD 或 null)",
                    ),
                    "rebuilt_count": serializers.IntegerField(
                        help_text="掃描的已完成番茄鐘筆數"
                    ),
                },
            ),
        },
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
            description=(
                "取得所有已建立的標籤名稱與 ID。\n\n"
                "支援透過 `name` 參數進行模糊遍尋（不區分大小寫）。"
            ),
            parameters=[
                OpenApiParameter(
                    name="name",
                    type=str,
                    location=OpenApiParameter.QUERY,
                    description=(
                        "依標籤名稱模糊遍尋（不區分大小寫），"
                        "例如 `?name=python` 將匹配所有包含 python 的標籤"
                    ),
                    required=False,
                ),
            ],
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

    stats_schema = extend_schema(
        tags=[VIEW_OBJ],
        summary="取得標籤統計資料（出現次數與共現排名）",
        description=(
            "回傳所有標籤的統計資料。\n\n"
            "每筆資料包含：\n"
            "- `id`, `name`: 標籤基本資訊\n"
            "- `occurrence_count`: 此標籤出現在多少個番茄鐘中（含未完成）\n"
            "- `completed_count`: 此標籤出現在多少個**已完成**（`is_completed=True`）的番茄鐘中\n"
            "- `top_cooccurrences`: 與此標籤同時出現次數最多的前 10 個標籤（陣列）\n"
        ),
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=TagStatsSerializer(many=True),
                description="標籤統計資料列表",
            )
        },
    )


# ──────────────────────────────────────────────
#  設備專用上傳 API 文件
# ──────────────────────────────────────────────


class DeviceUploadPomodoroSchema:
    """設備上傳文件的 OpenAPI 定義。"""

    device_upload_schema = extend_schema(
        tags=[PomodoroSchema.VIEW_OBJ],
        summary="設備專用 - 上傳完整番茄鐘紀錄",
        description=(
            "提供 ESP32 等硬體設備直接上傳**已完成或已中斷**的完整番茄鐘紀錄。\n\n"
            "### 特性說明：\n"
            "- **認證機制**：需於 HTTP Header 提供 `X-Device-ID` 與 `X-Device-Key`，"
            "不需要 User Token。\n"
            "- **自動綁定**：系統會透過 Header 自動識別並綁定對應的 `user` 與 `device`，"
            "Request Body 內不需提供。\n"
            "- **MicroPython 時間戳相容**：針對 ESP32 使用從 2000-01-01 起算的 MicroPython 紀元，\n"
            "  此 API 支援自動將數值類型的 `start_time` 與 `history.time` "
            "轉換為標準 Unix 紀元（自動加上 946684800 秒）。"
            "若傳入標準 ISO 8601 字串亦可正常接收。\n"
        ),
        parameters=[
            OpenApiParameter(
                name="X-Device-ID",
                type=str,
                location=OpenApiParameter.HEADER,
                description="設備的芯片 ID",
                required=True,
            ),
            OpenApiParameter(
                name="X-Device-Key",
                type=str,
                location=OpenApiParameter.HEADER,
                description="設備專屬憑證 Token",
                required=True,
            ),
        ],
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
            status.HTTP_401_UNAUTHORIZED: OpenApiResponse(
                response=dict,
                description="認證失敗 (或回傳 403)",
            ),
        },
        examples=[
            OpenApiExample(
                name="ESP32 上傳完整紀錄 (數值時間戳)",
                value={
                    "start_time": 766022400,
                    "is_completed": True,
                    "history": [
                        {"time": 766022400, "change": [0, 2], "msg": None},
                        {"time": 766023900, "change": [2, 1], "msg": "[102]"},
                        {"time": 766024500, "change": [1, 0], "msg": "[101]"},
                    ],
                    "tags": ["硬體"],
                },
                request_only=True,
            ),
        ],
    )


# ──────────────────────────────────────────────
#  番茄鐘 WebSocket 協議文件
# ──────────────────────────────────────────────


class PomodoroWsSchema:
    """番茄鐘 WebSocket 協議的 Swagger 文件定義。

    因為 OpenAPI 規範本身不支援 WebSocket 協議，這裡採用「Dummy GET 端點」的方式，
    讓 Swagger UI 能在統一的 API 文件中展示 WebSocket 的連線資訊與資料結構。
    """

    # 前端 → 後端：啟動番茄鐘的請求格式
    _ws_start_request = inline_serializer(
        name="番茄鐘啟動請求",
        fields={
            "action": serializers.CharField(help_text='固定為 "start"'),
            "device": serializers.CharField(
                required=False,
                allow_null=True,
                help_text="執行番茄鐘的裝置 ID（選填）",
            ),
            "camera": serializers.CharField(
                required=False,
                allow_null=True,
                help_text="攝影機裝置 ID（選填），傳入後 Server 會通知 Vision Manager 啟動視訊解析",
            ),
            "context": inline_serializer(
                name="番茄鐘設定",
                fields={
                    "target_count": serializers.IntegerField(
                        default=4,
                        help_text="目標輪數 (1~20)",
                    ),
                    "learning_t": serializers.FloatField(
                        default=25,
                        help_text="每次專注學習時長 (分鐘)",
                    ),
                    "short_rest_t": serializers.FloatField(
                        default=5,
                        help_text="每次短休息時長 (分鐘)",
                    ),
                    "long_rest_t": serializers.FloatField(
                        default=15,
                        help_text="每次長休息時長 (分鐘)",
                    ),
                    "long_rest_interval": serializers.IntegerField(
                        default=4,
                        help_text="每幾輪進入一次長休息",
                    ),
                },
            ),
        },
    )

    # 前端 → 後端：暫停/恢復/停止的請求格式
    _ws_signal_request = inline_serializer(
        name="番茄鐘控制請求",
        fields={
            "action": serializers.ChoiceField(
                choices=["pause", "resume", "stop"],
                help_text="操作類型",
            ),
            "msg": serializers.CharField(
                required=False,
                help_text="可選的備註訊息，會被記錄至歷史紀錄",
            ),
        },
    )

    # 後端 → 前端：狀態快照結構
    _ws_status_snapshot = inline_serializer(
        name="番茄鐘狀態快照",
        fields={
            "state": serializers.ChoiceField(
                choices=["IDLE", "WORK", "PAUSE"],
                help_text="主狀態",
            ),
            "sub_state": serializers.ChoiceField(
                choices=["LEARNING", "REST"],
                allow_null=True,
                help_text="次級狀態 (僅 WORK 狀態下有值)",
            ),
            "rest_type": serializers.ChoiceField(
                choices=["LONG_REST", "SHORT_REST"],
                allow_null=True,
                help_text="休息類型 (僅休息狀態下有值)",
            ),
            "countdown": serializers.FloatField(
                help_text="當前階段剩餘秒數",
            ),
            "current_count": serializers.IntegerField(
                help_text="當前進行的輪次",
            ),
            "target_count": serializers.IntegerField(
                help_text="目標總輪數",
            ),
            "learning_t": serializers.FloatField(
                help_text="學習時長 (分鐘)",
            ),
            "short_rest_t": serializers.FloatField(
                help_text="短休息時長 (分鐘)",
            ),
            "long_rest_t": serializers.FloatField(
                help_text="長休息時長 (分鐘)",
            ),
            "long_rest_interval": serializers.IntegerField(
                help_text="長休息間隔 (輪)",
            ),
            "start_time": serializers.FloatField(
                help_text="番茄鐘啟動時的 Unix 時間戳",
            ),
            "trigger_time": serializers.FloatField(
                help_text="下一次狀態自動切換的 Unix 時間戳",
            ),
            "history": serializers.ListField(
                child=serializers.DictField(),
                help_text=(
                    "API 輸出的語義化時間段格式。"
                    "每筆代表一個完整時間段，欄位："
                    "start_time（ISO 8601）, end_time（ISO 8601 or null）, "
                    "state（狀態名稱）, duration（float or null）, "
                    "action_code（int or null, 唯讀）, action_name（str or null, 查表生成）, "
                    "note（str or null, 前端可修改）"
                ),
            ),
        },
    )

    # 後端 → 前端：推送訊息結構
    _ws_server_message = inline_serializer(
        name="番茄鐘伺服器推送訊息",
        fields={
            "type": serializers.ChoiceField(
                choices=[
                    "started",
                    "status",
                    "completed",
                    "stopped",
                    "error",
                ],
                help_text="訊息類型",
            ),
            "message": serializers.CharField(
                required=False,
                help_text="人類可讀的訊息說明",
            ),
            "pomodoro_id": serializers.IntegerField(
                required=False,
                help_text="番茄鐘資料庫紀錄 ID (僅 started 時回傳)",
            ),
            "status": serializers.DictField(
                required=False,
                help_text="番茄鐘狀態快照 (詳見狀態快照結構)",
            ),
            "ai_event": serializers.CharField(
                required=False,
                allow_null=True,
                help_text=(
                    "AI 觸發事件名稱（僅在 AI 自動暫停／恢復時的 status 訊息中出現，"
                    "例如 'Sleeping', 'No_Face', 'Normal'）"
                ),
            ),
        },
    )

    pomodoro_timer_ws_schema = extend_schema(
        tags=["番茄鐘 WebSocket"],
        summary="【WS】番茄鐘即時控制 - 計時與狀態推送",
        description="""\
## ⚠️ 此端點為 WebSocket，非 HTTP 請求

> 連線網址：`ws://{{host}}/pomodoros/ws/timer/`

---

## 連線流程

| 步驟 | 方向 | 說明 |
|:---:|:---:|:---|
| 1 | Client → Server | 建立 WebSocket 連線 |
| 2 | Server | 接受連線，等待 Client 發送 `start` 指令 |
| 3 | Client → Server | 發送 `start` 動作並附帶番茄鐘設定 |
| 4 | Server → Client | 回傳 `started` 確認，開始每秒推送 `status` |
| 5 | Client → Server | 隨時可發送 `pause` / `resume` / `stop` |
| 6 | Server → Client | 完成時推送 `completed`，手動停止推送 `stopped` |
| 7 | — | 斷線自動停止計時並保存紀錄 |

---

## Client → Server 訊息格式

### 1. 啟動番茄鐘 (`start`)

```json
{
  "action": "start",
  "device": "esp32-device-uuid",
  "camera": "cam-device-uuid",
  "context": {
    "target_count": 4,
    "learning_t": 25,
    "short_rest_t": 5,
    "long_rest_t": 15,
    "long_rest_interval": 4
  }
}
```

頂層欄位說明：

| 欄位 | 類型 | 必填 | 說明 |
|:---|:---:|:---:|:---|
| `action` | str | ✅ | 固定為 `"start"` |
| `device` | str | ❌ | 執行番茄鐘的裝置 Device ID |
| `camera` | str | ❌ | 攝影機裝置 Device ID，傳入後 Server 會通知 Vision Manager 啟動視訊解析 |
| `context` | obj | ❌ | 番茄鐘計時設定（詳見下表），未提供則全部使用預設值 |

`context` 欄位說明（全部選填，未提供採用內建預設值）：

| 欄位 | 類型 | 預設 | 說明 |
|:---|:---:|:---:|:---|
| `target_count` | int | 4 | 目標完成輪數 |
| `learning_t` | float | 25 | 每次專注學習時長 (分鐘) |
| `short_rest_t` | float | 5 | 短休息時長 (分鐘) |
| `long_rest_t` | float | 15 | 長休息時長 (分鐘) |
| `long_rest_interval` | int | 4 | 每幾輪進入一次長休息 |

### 2. 暫停番茄鐘 (`pause`)

```json
{"action": "pause", "msg": "去接電話"}
```

### 3. 恢復番茄鐘 (`resume`)

```json
{"action": "resume"}
```

### 4. 停止番茄鐘 (`stop`)

```json
{"action": "stop", "msg": "提前結束"}
```

> `msg` 為選填欄位，用於記錄操作原因至歷史紀錄。

---

## Server → Client 訊息格式

### 1. 啟動確認 (`started`)

番茄鐘成功啟動後回傳：

```json
{
  "type": "started",
  "message": "番茄鐘已啟動",
  "pomodoro_id": 42,
  "status": { ... }
}
```

### 2. 定期狀態推送 (`status`)

每秒自動推送一次，包含完整狀態快照：

```json
{
  "type": "status",
  "status": {
    "state": "WORK",
    "sub_state": "LEARNING",
    "rest_type": null,
    "countdown": 1423.5,
    "current_count": 1,
    "target_count": 4,
    "learning_t": 25,
    "short_rest_t": 5,
    "long_rest_t": 15,
    "long_rest_interval": 4,
    "start_time": 1710892800.0,
    "trigger_time": 1710894300.0,
    "history": [...]
  }
}
```

### 3. 完成通知 (`completed`)

所有輪次完成後推送：

```json
{
  "type": "completed",
  "message": "番茄鐘已完成所有輪次！",
  "status": { ... }
}
```

### 4. 停止通知 (`stopped`)

手動停止後回傳：

```json
{
  "type": "stopped",
  "message": "番茄鐘已手動停止",
  "status": { ... }
}
```

### 5. 錯誤訊息 (`error`)

操作不合法時回傳：

```json
{"type": "error", "message": "番茄鐘已在運行中，請先停止再重新啟動"}
```

---

## 狀態快照 (`status`) 欄位說明

| 欄位 | 類型 | 說明 |
|:---|:---:|:---|
| `state` | str | 主狀態：`IDLE` / `WORK` / `PAUSE` |
| `sub_state` | str\\|null | 次級狀態：`LEARNING` / `REST`（僅 WORK 時有值） |
| `rest_type` | str\\|null | 休息類型：`LONG_REST` / `SHORT_REST` |
| `countdown` | float | 當前階段剩餘秒數 |
| `current_count` | int | 當前輪次 |
| `target_count` | int | 目標總輪數 |
| `start_time` | float | 番茄鐘啟動的 Unix 時間戳 |
| `trigger_time` | float | 下一次自動切換的 Unix 時間戳 |
| `history` | list | 狀態變化歷程列表 |

---

## 狀態流轉圖

```
IDLE ──(start)──→ WORK/LEARNING
                    │
              (countdown=0)
                    ↓
              WORK/REST (SHORT_REST or LONG_REST)
                    │
              (countdown=0)
                    ↓
              WORK/LEARNING (current_count++)
                    │
           (current_count > target)
                    ↓
                   IDLE (completed)

任意 WORK ──(pause)──→ PAUSE ──(resume)──→ WORK
任意非 IDLE ──(stop)──→ IDLE (stopped)
```

---

## AI 事件推送補充說明

當 Vision Manager 偵測到疲勞事件（睡覺、無人臉）時，Server 會**主動推送** `status` 訊息，
並附帶額外的 `ai_event` 欄位，前端可據此顯示 AI 介入提示：

```json
{
  "type": "status",
  "status": { "state": "PAUSE", "sub_state": null, "countdown": 800.0, "..." : "..." },
  "ai_event": "Sleeping"
}
```

| `ai_event` 值 | 觸發條件 | 番茄鐘動作 |
|:---|:---|:---|
| `"Sleeping"` | 偵測到閉眼 (code=21) | 學習中自動暫停 |
| `"No_Face"` | 畫面無人臉 (code=20) | 學習中自動暫停 |
| `"Normal"` | 偵測到使用者回來 (code=10) | 若為 AI 暫停則自動恢復 |

> 休息階段（`sub_state == REST`）不會因 AI 事件而暫停。

---

## 注意事項
- 番茄鐘運行期間斷線，Server 會自動停止計時並將紀錄保存至資料庫
- 已登入使用者的番茄鐘紀錄會自動與帳號關聯
- `context` 僅接受白名單欄位，其他欄位會被忽略
- 同一連線同時只能運行一個番茄鐘
- `device` 、 `camera` 欄位接受裝置 UUID 字串，格式錯誤會被忽略並記錄警告
        """,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=_ws_server_message,
                description="伺服器推送的訊息結構",
                examples=[
                    OpenApiExample(
                        name="啟動確認",
                        value={
                            "type": "started",
                            "message": "番茄鐘已啟動",
                            "pomodoro_id": 42,
                            "status": {
                                "state": "WORK",
                                "sub_state": "LEARNING",
                                "rest_type": None,
                                "countdown": 1500.0,
                                "current_count": 1,
                                "target_count": 4,
                            },
                        },
                        response_only=True,
                    ),
                    OpenApiExample(
                        name="定期狀態推送 - 學習中",
                        value={
                            "type": "status",
                            "status": {
                                "state": "WORK",
                                "sub_state": "LEARNING",
                                "rest_type": None,
                                "countdown": 1423.5,
                                "current_count": 1,
                                "target_count": 4,
                            },
                        },
                        response_only=True,
                    ),
                    OpenApiExample(
                        name="定期狀態推送 - 短休息中",
                        value={
                            "type": "status",
                            "status": {
                                "state": "WORK",
                                "sub_state": "REST",
                                "rest_type": "SHORT_REST",
                                "countdown": 245.0,
                                "current_count": 1,
                                "target_count": 4,
                            },
                        },
                        response_only=True,
                    ),
                    OpenApiExample(
                        name="定期狀態推送 - 暫停中",
                        value={
                            "type": "status",
                            "status": {
                                "state": "PAUSE",
                                "sub_state": None,
                                "rest_type": None,
                                "countdown": 800.0,
                                "current_count": 2,
                                "target_count": 4,
                            },
                        },
                        response_only=True,
                    ),
                    OpenApiExample(
                        name="正常完成",
                        value={
                            "type": "completed",
                            "message": "番茄鐘已完成所有輪次！",
                            "status": {
                                "state": "IDLE",
                                "sub_state": None,
                                "current_count": 5,
                                "target_count": 4,
                            },
                        },
                        response_only=True,
                    ),
                    OpenApiExample(
                        name="手動停止",
                        value={
                            "type": "stopped",
                            "message": "番茄鐘已手動停止",
                            "status": {
                                "state": "IDLE",
                                "sub_state": None,
                                "countdown": 0,
                                "current_count": 2,
                                "target_count": 4,
                            },
                        },
                        response_only=True,
                    ),
                    OpenApiExample(
                        name="錯誤 - 重複啟動",
                        value={
                            "type": "error",
                            "message": "番茄鐘已在運行中，請先停止再重新啟動",
                        },
                        response_only=True,
                    ),
                ],
            ),
        },
    )
