# device/docs.py
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
    inline_serializer,
)
from rest_framework import serializers, status

from devices.serializers import DeviceRegisterSerializer, DeviceSerializer


class BroadcastSchema:
    #  廣播控制 文件

    _broadcast_status_response = inline_serializer(
        name="廣播狀態回應",
        fields={"is_broadcasting": serializers.BooleanField()},
    )

    _broadcast_action_response = inline_serializer(
        name="廣播操作回應",
        fields={
            "status": serializers.CharField(),
            "pid": serializers.IntegerField(required=False),
        },
    )

    broadcast_get_schema = extend_schema(
        tags=["廣播控制"],
        summary="查詢廣播狀態",
        description="查詢 UDP 廣播腳本是否正在執行中。",
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=_broadcast_status_response,
                description="回傳當前廣播是否執行中",
            ),
        },
    )

    broadcast_post_schema = extend_schema(
        tags=["廣播控制"],
        summary="控制廣播開關",
        description='傳入 `{"action": "start"}` 或 `{"action": "stop"}` 來啟動或停止 UDP 廣播。',
        request=inline_serializer(
            name="廣播控制請求",
            fields={
                "action": serializers.ChoiceField(
                    choices=["start", "stop"],
                    help_text="操作類型：start 啟動廣播 / stop 停止廣播",
                ),
            },
        ),
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=_broadcast_action_response,
                description="操作成功",
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                response=dict,
                description="操作失敗或無效指令",
                examples=[
                    OpenApiExample(
                        name="廣播已在執行",
                        value={"status": "廣播已經在執行中"},
                    ),
                    OpenApiExample(
                        name="無效指令",
                        value={"error": "無效的指令"},
                    ),
                ],
            ),
        },
        examples=[
            OpenApiExample(
                name="啟動廣播",
                value={"action": "start"},
                request_only=True,
            ),
            OpenApiExample(
                name="停止廣播",
                value={"action": "stop"},
                request_only=True,
            ),
        ],
    )


#  裝置 CRUD 文件
class DeviceSchema:
    VIEW_OBJ = "設備"

    device_list_schema = extend_schema_view(
        list=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"查詢{VIEW_OBJ}列表",
            description="取得當前登入使用者擁有的所有裝置，支援分頁與過濾。",
            responses={
                status.HTTP_200_OK: OpenApiResponse(
                    response=DeviceSerializer(many=True),
                    description="回傳當前使用者的裝置列表",
                ),
            },
        ),
        retrieve=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"取得特定{VIEW_OBJ}詳情",
            description="依 ID 取得特定裝置的詳細資訊。",
            responses={
                status.HTTP_200_OK: OpenApiResponse(
                    response=DeviceSerializer,
                    description="回傳裝置詳細資訊",
                ),
                status.HTTP_404_NOT_FOUND: OpenApiResponse(
                    response=dict,
                    description="裝置不存在",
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
            description="新增一個裝置，owner 會自動綁定為當前登入的使用者，key 由後端自動產生。",
            request=DeviceRegisterSerializer,
            responses={
                status.HTTP_201_CREATED: OpenApiResponse(
                    response=DeviceRegisterSerializer,
                    description="裝置建立成功",
                ),
                status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                    response=dict,
                    description="資料驗證失敗",
                    examples=[
                        OpenApiExample(
                            name="建立失敗",
                            value={"device_name": ["此欄位為必填。"]},
                        )
                    ],
                ),
            },
            examples=[
                OpenApiExample(
                    name="新增番茄鐘",
                    value={
                        "id": "<芯片id>",
                        "device_name": "我的番茄鐘",
                        "device_type": "pomodoro",
                    },
                    request_only=True,
                ),
                OpenApiExample(
                    name="新增攝影機",
                    value={
                        "id": "<芯片id>",
                        "device_name": "客廳攝影機",
                        "device_type": "camera",
                    },
                    request_only=True,
                ),
            ],
        ),
        update=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"完整更新{VIEW_OBJ}",
            description="使用 PUT 完整更新指定裝置的所有可寫欄位。",
            request=DeviceSerializer,
            responses={
                status.HTTP_200_OK: OpenApiResponse(
                    response=DeviceSerializer,
                    description="更新成功，回傳更新後的裝置資訊",
                ),
                status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                    response=dict,
                    description="資料驗證失敗",
                ),
                status.HTTP_404_NOT_FOUND: OpenApiResponse(
                    response=dict,
                    description="裝置不存在",
                ),
            },
        ),
        partial_update=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"部分更新{VIEW_OBJ}",
            description="使用 PATCH 只更新指定欄位，不需要傳入所有欄位。",
            request=DeviceSerializer,
            responses={
                status.HTTP_200_OK: OpenApiResponse(
                    response=DeviceSerializer,
                    description="部分更新成功",
                ),
                status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                    response=dict,
                    description="資料驗證失敗",
                ),
            },
            examples=[
                OpenApiExample(
                    name="只改裝置名稱",
                    value={"device_name": "臥室番茄鐘"},
                    request_only=True,
                ),
            ],
        ),
        destroy=extend_schema(
            tags=[VIEW_OBJ],
            summary=f"刪除{VIEW_OBJ}",
            description="刪除指定的裝置（硬刪除）。",
            responses={
                status.HTTP_204_NO_CONTENT: OpenApiResponse(
                    response=None,
                    description="刪除成功，無回傳內容",
                ),
                status.HTTP_404_NOT_FOUND: OpenApiResponse(
                    response=dict,
                    description="裝置不存在",
                ),
            },
        ),
    )

    device_check_key_schema = extend_schema(
        tags=[VIEW_OBJ],
        summary=f"查詢並領取{VIEW_OBJ}憑證 (Key)",
        description=(
            "給 ESP32 等設備輪詢領取 Key 的專用端點。\n\n"
            "這是一個特殊端點，**不需要**登入認證，但是：\n"
            "1. 僅允許憑 `device_id` 領取。\n"
            "2. 設備在資料庫必須是被註冊的狀態（前端已新增該設備）。\n"
            "3. 每台設備的 Key 只能成功被領取一次（閱後即焚標記），具有防護機制。"
        ),
        auth=[],  # 關閉 Swagger UI 上的 Auth 鎖頭
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=inline_serializer(
                    name="領取成功或等待中",
                    fields={
                        "status": serializers.ChoiceField(choices=["success", "pending"]),
                        "key": serializers.CharField(
                            required=False, help_text="僅在 success 時回傳"
                        ),
                    },
                ),
                description="狀態回傳（pending/success）",
                examples=[
                    OpenApiExample(
                        name="等待審核 (pending)",
                        value={"status": "pending"},
                        response_only=True,
                    ),
                    OpenApiExample(
                        name="領取成功 (success)",
                        value={"status": "success", "key": "e3b0c44298fc1c14..."},
                        response_only=True,
                    ),
                ],
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                response=dict,
                description="缺少必要參數",
                examples=[
                    OpenApiExample(
                        name="缺少 ID",
                        value={"error": "缺少 chip_id 參數"},
                    )
                ],
            ),
            status.HTTP_403_FORBIDDEN: OpenApiResponse(
                response=dict,
                description="Key 已被領取過，拒絕再次提供",
                examples=[
                    OpenApiExample(
                        name="已被領取過",
                        value={
                            "status": "already_provisioned",
                            "error": (
                                "此設備的 Key 已被領取。若需重新配對，請在後台刪除設備後重試。"
                            ),
                        },
                    )
                ],
            ),
        },
    )


# ──────────────────────────────────────────────
#  WebSocket 協議 文件
# ──────────────────────────────────────────────


class WsSchema:
    """
    WebSocket 協議的 Swagger 文件定義。

    因為 OpenAPI 規範本身不支援 WebSocket 協議，這裡採用「Dummy GET 端點」的方式，
    讓 Swagger UI 能在統一的 API 文件中展示 WebSocket 的連線資訊與資料結構。
    """

    # 伺服器 → 前端：設備被發現時推送的資料格式
    _ws_push_serializer = inline_serializer(
        name="設備配對推送訊息",
        fields={
            "ip": serializers.IPAddressField(
                help_text="設備的區域網路 IP，由伺服器從 UDP 封包來源解析注入"
            ),
            "chip_id": serializers.CharField(
                help_text="設備唯一識別碼（通常為 ESP32 的 MAC 或芯片 ID）"
            ),
            "device_type": serializers.CharField(
                help_text='設備類型，如 "pomodoro"、"camera"、"other"'
            ),
            "device_name": serializers.CharField(
                required=False,
                help_text="設備自報名稱（選填）",
            ),
        },
    )

    device_pairing_ws_schema = extend_schema(
        tags=["設備配對"],
        summary="【WS】設備配對 - 監聽 UDP 廣播",
        description="""
## ⚠️ 此端點為 WebSocket，非 HTTP 請求

> 連線網址：`ws://{{host}}/devices/ws/pairing/`

---

## 連線流程

| 步驟 | 方向 | 說明 |
|:---:|:---:|:---|
| 1 | Client → Server | 建立 WebSocket 連線 |
| 2 | Server | 自動開始監聽 UDP Port `50005` 等待設備廣播 |
| 3 | Server → Client | 每當偵測到新設備，立即推送 **Text Frame (JSON)** |
| 4 | Client → Server | 斷開連線後，Server 自動釋放 UDP Socket |

---

## 伺服器推送格式 (Server → Client)

當區域網路內有設備（ESP32）透過 UDP 廣播發現自己時，
伺服器會將封包內容加上 `ip` 欄位後，以 **JSON 字串**推送給前端。

範例 payload：
```json
{
  "ip": "192.168.1.105",
  "chip_id": "abc123ef",
  "device_type": "pomodoro",
}
```

---

## 注意事項
- 同一時間只允許一個 WebSocket 連線監聽（唯一的 UDP Socket 綁定在 Port 50005）
- 斷線後 UDP Socket 會自動釋放，無需手動清理
        """,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=_ws_push_serializer,
                description="伺服器推送的設備發現訊息",
                examples=[
                    OpenApiExample(
                        name="發現一個番茄鐘",
                        value={
                            "ip": "192.168.1.105",
                            "chip_id": "abc123ef",
                            "device_type": "pomodoro",
                        },
                        response_only=True,
                    ),
                    OpenApiExample(
                        name="發現一個攝影機",
                        value={
                            "ip": "192.168.1.200",
                            "chip_id": "deadbeef",
                            "device_type": "camera",
                        },
                        response_only=True,
                    ),
                ],
            ),
        },
    )

    # 伺服器 → 前端/設備：狀態同步與操作回應
    _ws_status_message_serializer = inline_serializer(
        name="設備狀態與操作訊息",
        fields={
            "type": serializers.CharField(
                help_text=(
                    '訊息類型，例如 "pong", "pomodoro_started_ack", "pomodoro_updated_ack", "error"'
                )
            ),
            "status": serializers.CharField(required=False),
            "datetime": serializers.ListField(
                child=serializers.IntegerField(),
                required=False,
                help_text="時間同步陣列 [year, month, day, weekday, hour, minute, second, 0]",
            ),
            "pomodoro_id": serializers.IntegerField(required=False),
            "message": serializers.CharField(required=False),
            "errors": serializers.DictField(required=False),
        },
    )

    device_status_ws_schema = extend_schema(
        tags=["設備狀態與同步"],
        summary="【WS】設備狀態與控制 - 持久連線",
        description="""
## ⚠️ 此端點為 WebSocket，非 HTTP 請求

> 連線網址：`ws://{{host}}/devices/ws/status/<device_id>/`

---

## 建立連線特性
- 連線時 Server 會驗證 `device_id` 是否存在，若不存在會自動關閉連線。
- 連線成功後，Server 自動更新設備為 `is_online=True` 並記錄 `last_seen`。
- 連線成功的第一時間，Server 會主動下發時間同步訊息 (不帶 type)。

```json
{
  "status": "alive",
  "datetime": [2026, 3, 23, 1, 16, 20, 30, 0]
}
```

---

## 訊息通訊格式 (Client <-> Server)

### 1. 心跳機制 (Ping / Pong)
設備定時發送 Ping 維持連線並同步時間：
- **Client 發送**: `{"type": "ping"}`
- **Server 回應**: `{"type": "pong", "status": "alive", "datetime": [...]}`

### 2. 番茄鐘開始 (pomodoro_started)
設備開始番茄鐘計時時發送資料：
- **Client 發送**: 
```json
{
  "type": "pomodoro_started",
  "data": {
    "start_time": "2026-03-23T16:00:00+08:00",
    "summary": "專注任務"
  }
}
```
- **Server 成功回應**: `{"type": "pomodoro_started_ack", "pomodoro_id": 123}`
- **Server 失敗回應**: `{"type": "error", "message": "番茄鐘建立失敗", "errors": {...}}`

### 3. 番茄鐘狀態更新 (pomodoro_updated)
設備在切換狀態 (如進入休息) 時同步：
- **Client 發送**:
```json
{
  "type": "pomodoro_updated",
  "pomodoro_id": 123,
  "data": {
    "history": [{"time": 1710000000, "change": [0, 1], "msg": "Start"}],
    "is_completed": false
  }
}
```
- **Server 成功回應**: `{"type": "pomodoro_updated_ack", "status": "success"}`
- **Server 失敗回應**: `{"type": "error", "message": "缺少 pomodoro_id"}` 或其他錯誤訊息
        """,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=_ws_status_message_serializer,
                description="伺服器回應或推送的訊息結構",
            ),
        },
    )
