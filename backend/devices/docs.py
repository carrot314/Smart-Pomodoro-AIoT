# device/docs.py
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
    inline_serializer,
)
from rest_framework import serializers, status

from devices.serializers import DeviceSerializer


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
    VIEW_OBJ = "裝置"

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
            request=DeviceSerializer,
            responses={
                status.HTTP_201_CREATED: OpenApiResponse(
                    response=DeviceSerializer,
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
                    value={"device_name": "我的番茄鐘", "device_type": "pomodoro"},
                    request_only=True,
                ),
                OpenApiExample(
                    name="新增攝影機",
                    value={"device_name": "客廳攝影機", "device_type": "camera"},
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
