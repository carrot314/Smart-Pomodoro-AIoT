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
                        "camera": "cam-001",
                        "start_time": "2026-03-19T08:00:00+08:00",
                        "end_time": "2026-03-19T08:25:00+08:00",
                        "history": [
                            {
                                "time": 1710892800.0,
                                "change": [0, 1],
                                "msg": "Start working",
                                "note": "Focus mode",
                            },
                            {
                                "time": 1710894300.0,
                                "change": [1, 2],
                                "msg": "Finish working",
                                "note": "Well done",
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
                    "狀態變化歷程列表，每個項目包含 time (Unix timestamp), change [from, to], msg"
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
  "context": {
    "target_count": 4,
    "learning_t": 25,
    "short_rest_t": 5,
    "long_rest_t": 15,
    "long_rest_interval": 4
  }
}
```

`context` 中所有欄位皆為**選填**，未提供的欄位會採用內建預設值。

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

## 注意事項
- 番茄鐘運行期間斷線，Server 會自動停止計時並將紀錄保存至資料庫
- 已登入使用者的番茄鐘紀錄會自動與帳號關聯
- `context` 僅接受白名單欄位，其他欄位會被忽略
- 同一連線同時只能運行一個番茄鐘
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
