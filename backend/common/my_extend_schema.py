from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    inline_serializer,
)
from rest_framework import serializers, status


def get_details_extend_schema(response_serializer, view_obj: str, key: tuple):
    """
    自動生成 extend_schema 用於 GET 詳細資料 API
    key: (param_name: str, param_type: OpenApiTypes)
    """
    param_name, param_type = key

    return extend_schema(
        tags=[view_obj],
        summary=f"獲得特定 {view_obj} 的信息",
        description=f"傳入一個 {view_obj} 的 ID，獲得其公開信息",
        request=None,
        parameters=[
            OpenApiParameter(
                name=param_name,
                type=param_type,
                location=OpenApiParameter.PATH,
                description=f"{view_obj} 的 ID",
                required=True,
            )
        ],
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=response_serializer,
                description=f"傳入的 {view_obj} ID 存在則回傳該 {view_obj} 數據",
            ),
            status.HTTP_404_NOT_FOUND: OpenApiResponse(
                response=dict,
                description=f"傳入的 {view_obj} ID 不存在或已刪除",
                examples=[
                    OpenApiExample(
                        name="查詢失敗",
                        summary=f"傳入的 {view_obj} ID 不存在",
                        value={"detail": "Not found."},
                    )
                ],
            ),
        },
    )


def create_object_extend_schema(
    request_serializer,
    response_serializer,
    view_obj: str,
    need_permissions=True,
    upload=False,
):
    response = {
        status.HTTP_201_CREATED: OpenApiResponse(
            response=response_serializer,
            description=f"校驗數據無誤後將{view_obj}存儲到資料庫中，返回{view_obj}信息",
        ),
        status.HTTP_400_BAD_REQUEST: OpenApiResponse(
            response=dict,
            description="數據有問題時回傳錯誤原因",
            examples=[
                OpenApiExample(
                    name="創建失敗",
                    summary="創建信息未通過",
                    description="填寫的信息存在錯誤內容",
                    value={"錯誤字段": ["錯誤原因"]},
                )
            ],
        ),
    }

    if need_permissions:
        response.update(
            {
                status.HTTP_403_FORBIDDEN: OpenApiResponse(
                    response=None, description="無權限用戶試圖操作時拒絕本次行為"
                ),
            }
        )
    if upload:
        return extend_schema(
            tags=[view_obj],
            summary=f"創建{view_obj}",
            description=f"創建新的{view_obj}",
            request={"multipart/form-data": request_serializer},
            responses=response,
        )

    return extend_schema(
        tags=[view_obj],
        summary=f"創建{view_obj}",
        description=f"創建新的{view_obj}",
        request=request_serializer,
        responses=response,
    )


def get_list_extend_schema(
    view_obj: str,
    response_serializer,
    extra_parameters=None,
    ordering_fields=None,
):
    parameters = [
        # 分頁
        OpenApiParameter(
            name="page",
            type=int,
            location=OpenApiParameter.QUERY,
            description="頁碼，處於第一頁時不顯示",
            required=False,
        ),
        OpenApiParameter(
            name="page_size",
            type=int,
            location=OpenApiParameter.QUERY,
            description="每頁顯示筆數",
            required=False,
        ),
    ]

    if extra_parameters:
        parameters.extend(extra_parameters)

    if ordering_fields:
        parameters.append(
            OpenApiParameter(
                name="ordering",
                type=str,
                location=OpenApiParameter.QUERY,
                description=f"排序字段(可加 - 代表倒序): {', '.join(ordering_fields)}",
                required=False,
            )
        )

    return extend_schema(
        tags=[view_obj],
        summary=f"查詢{view_obj}列表",
        description="支持通過傳參進行過濾查詢，並支援分頁與排序",
        parameters=parameters,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=inline_serializer(
                    name=f"{view_obj}列表",
                    fields={
                        "count": serializers.IntegerField(),
                        "next": serializers.URLField(required=False, allow_null=True),
                        "previous": serializers.URLField(
                            required=False, allow_null=True
                        ),
                        "results": response_serializer,
                    },
                ),
                description="分頁列表回應",
            ),
            status.HTTP_404_NOT_FOUND: OpenApiResponse(
                response=dict,
                description="頁數不合要求",
                examples=[
                    OpenApiExample(
                        name="查詢失敗",
                        summary="查詢失敗範例",
                        description="給出的 page 值不合法",
                        value={"detail": "無效的頁面。"},
                        response_only=True,
                        status_codes=["404"],
                    )
                ],
            ),
        },
    )


def updata_object_extend_schema(
    request_serializer,
    response_serializer,
    view_obj: str,
    setid: int | str,
    need_permissions=True,
):
    response = {
        status.HTTP_200_OK: OpenApiResponse(
            response=response_serializer,
            description=f"校驗數據無誤後將{view_obj}存儲到資料庫中，返回{view_obj}信息",
        ),
        status.HTTP_400_BAD_REQUEST: OpenApiResponse(
            response=dict,
            description="數據有問題時回傳錯誤原因",
            examples=[
                OpenApiExample(
                    name="創建失敗",
                    summary="創建信息未通過",
                    description="填寫的信息存在錯誤內容",
                    value={"錯誤字段": ["錯誤原因"]},
                )
            ],
        ),
    }

    if need_permissions:
        response.update(
            {
                status.HTTP_403_FORBIDDEN: OpenApiResponse(
                    response=None, description="無權限用戶試圖操作時拒絕本次行為"
                ),
            }
        )

    return extend_schema(
        tags=[view_obj],
        summary=f"更新{view_obj}",
        description=f"更新已有{view_obj}",
        request=request_serializer,
        parameters=[
            OpenApiParameter(
                name=setid,
                type=int | str,
                location=OpenApiParameter.PATH,
                description=f"傳入的{view_obj} ID",
                required=True,
            ),
        ],
        responses=response,
    )


def delete_object_extend_schema(
    view_obj: str,
    setid: int | str,
):
    return extend_schema(
        tags=[view_obj],
        summary=(f"註銷/刪除{view_obj}"),
        description=(f"用戶可註銷/刪除自己的{view_obj}。後端實現部分為軟刪除"),
        parameters=(
            [
                OpenApiParameter(
                    name=setid,
                    type=str,
                    location=OpenApiParameter.PATH,
                    description=f"要操作的{view_obj} ID",
                    required=True,
                )
            ]
        ),
        responses=(
            {
                status.HTTP_200_OK: OpenApiResponse(
                    description=f"驗證為本人操作後將{view_obj}進行軟刪除隱藏，狀態碼200",
                    response=None,
                ),
                status.HTTP_403_FORBIDDEN: OpenApiResponse(
                    description="若非傳遞註銷/刪除操作的非用戶本人，則拒絕操作，狀態碼403",
                    response=None,
                ),
            }
        ),
    )


def check_is_acteve_extend_schema(view_obj: str, check: tuple[str, str]):
    """
    check:(值名,描述)
    """
    check_key, check_value = check
    return extend_schema(
        tags=[f"{view_obj}"],
        summary=f"檢查{view_obj}是否啟用",
        description=f"透過 {check_key} 查詢使用者是否啟用",
        parameters=[
            OpenApiParameter(
                name=f"{check_value}",
                type=str,
                location=OpenApiParameter.PATH,
                description=f"檢查 {check_key}是否存在",
                required=True,
            ),
        ],
        responses={
            status.HTTP_200_OK: OpenApiResponse(description=f"{view_obj}可使用"),
            status.HTTP_403_FORBIDDEN: OpenApiResponse(description=f"{view_obj}未啟用"),
            status.HTTP_404_NOT_FOUND: OpenApiResponse(description=f"{view_obj}不存在"),
        },
    )

def delete_list_extend_schema(
    view_obj: str,request_serializer,
):
    return extend_schema(
        tags=[view_obj],
        summary=(f"註銷/刪除{view_obj}"),
        description=(f"用戶可註銷/刪除自己的{view_obj}"),
        request=request_serializer,
        responses=(
            {
                status.HTTP_200_OK: OpenApiResponse(
                    description=f"驗證為本人操作後將{view_obj}進行軟刪除隱藏，狀態碼200",
                    response=None,
                ),
                status.HTTP_403_FORBIDDEN: OpenApiResponse(
                    description="若傳遞註銷/刪除操作的非用戶本人，則拒絕操作，狀態碼403",
                    response=None,
                ),
            }
        ),
    )
