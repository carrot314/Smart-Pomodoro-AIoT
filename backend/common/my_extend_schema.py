from __future__ import annotations

from typing import Any

from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    inline_serializer,
)
from rest_framework import serializers, status


def get_details_extend_schema(
    response_serializer: Any,
    view_obj: str,
    key: tuple[str, type],
    operation_id: str | None = None,
) -> Any:
    """產生用於 GET 詳細資料 API 的 extend_schema 裝飾器

    根據傳入的 Serializer 與物件名稱，自動組裝包含 200 / 404 回應範例的
    OpenAPI 文件描述。

    Args:
        response_serializer (Any): 回應所使用的 DRF Serializer 類別或實例
        view_obj (str): API 文件中顯示的物件名稱（如「賬號」）
        key (tuple[str, type]): 路徑參數 (參數名, 參數型別) 的元組
        operation_id (str | None): 自定義的 operationId，預設為 None（由 drf-spectacular 自動生成）

    Returns:
        Any: drf-spectacular 的 extend_schema 裝飾器
    """
    param_name, param_type = key

    return extend_schema(
        operation_id=operation_id,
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
    request_serializer: Any,
    response_serializer: Any,
    view_obj: str,
    need_permissions: bool = True,
    upload: bool = False,
) -> Any:
    """產生用於 POST 創建物件 API 的 extend_schema 裝飾器

    支援一般 JSON 請求與 multipart/form-data 上傳兩種模式。

    Args:
        request_serializer (Any): 請求所使用的 DRF Serializer 類別或實例
        response_serializer (Any): 回應所使用的 DRF Serializer 類別或實例
        view_obj (str): API 文件中顯示的物件名稱
        need_permissions (bool): 是否需要在文件中加入 403 回應說明，預設為 True
        upload (bool): 是否為檔案上傳模式（使用 multipart/form-data），預設為 False

    Returns:
        Any: drf-spectacular 的 extend_schema 裝飾器
    """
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
    response_serializer: Any,
    extra_parameters: list[OpenApiParameter] | None = None,
    ordering_fields: list[str] | None = None,
    operation_id: str | None = None,
) -> Any:
    """產生用於 GET 列表 API 的 extend_schema 裝飾器

    自動加入分頁 (page, page_size) 參數，可選擇性加入額外過濾參數與排序欄位。

    Args:
        view_obj (str): API 文件中顯示的物件名稱
        response_serializer (Any): 回應所使用的 DRF Serializer 類別或實例
        extra_parameters (list[OpenApiParameter] | None): 額外的查詢參數列表，預設為 None
        ordering_fields (list[str] | None): 支援排序的欄位名稱列表，預設為 None
        operation_id (str | None): 自定義的 operationId，預設為 None（由 drf-spectacular 自動生成）

    Returns:
        Any: drf-spectacular 的 extend_schema 裝飾器
    """
    parameters: list[OpenApiParameter] = [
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
        operation_id=operation_id,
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


def update_object_extend_schema(
    request_serializer: Any,
    response_serializer: Any,
    view_obj: str,
    setid: str,
    need_permissions: bool = True,
) -> Any:
    """產生用於 PUT/PATCH 更新物件 API 的 extend_schema 裝飾器

    Args:
        request_serializer (Any): 請求所使用的 DRF Serializer 類別或實例
        response_serializer (Any): 回應所使用的 DRF Serializer 類別或實例
        view_obj (str): API 文件中顯示的物件名稱
        setid (str): 路徑參數名稱（如 "user_id"）
        need_permissions (bool): 是否需要在文件中加入 403 回應說明，預設為 True

    Returns:
        Any: drf-spectacular 的 extend_schema 裝飾器
    """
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
                    name="更新失敗",
                    summary="更新信息未通過",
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
                type=str,
                location=OpenApiParameter.PATH,
                description=f"傳入的{view_obj} ID",
                required=True,
            ),
        ],
        responses=response,
    )


def delete_object_extend_schema(
    view_obj: str,
    setid: str,
) -> Any:
    """產生用於 DELETE 刪除物件 API 的 extend_schema 裝飾器

    Args:
        view_obj (str): API 文件中顯示的物件名稱
        setid (str): 路徑參數名稱（如 "user_id"）

    Returns:
        Any: drf-spectacular 的 extend_schema 裝飾器
    """
    return extend_schema(
        tags=[view_obj],
        summary=f"註銷/刪除{view_obj}",
        description=f"用戶可註銷/刪除自己的{view_obj}。後端實現部分為軟刪除",
        parameters=[
            OpenApiParameter(
                name=setid,
                type=str,
                location=OpenApiParameter.PATH,
                description=f"要操作的{view_obj} ID",
                required=True,
            )
        ],
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                description=f"驗證為本人操作後將{view_obj}進行軟刪除隱藏，狀態碼200",
                response=None,
            ),
            status.HTTP_403_FORBIDDEN: OpenApiResponse(
                description="若非傳遞註銷/刪除操作的非用戶本人，則拒絕操作，狀態碼403",
                response=None,
            ),
        },
    )


def check_is_active_extend_schema(
    view_obj: str,
    check: tuple[str, str],
) -> Any:
    """產生用於檢查物件是否啟用的 extend_schema 裝飾器

    Args:
        view_obj (str): API 文件中顯示的物件名稱
        check (tuple[str, str]): (檢查值名稱, 路徑參數顯示名稱) 的元組

    Returns:
        Any: drf-spectacular 的 extend_schema 裝飾器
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
    view_obj: str,
    request_serializer: Any,
) -> Any:
    """產生用於批次刪除物件 API 的 extend_schema 裝飾器

    Args:
        view_obj (str): API 文件中顯示的物件名稱
        request_serializer (Any): 請求所使用的 DRF Serializer 類別或實例

    Returns:
        Any: drf-spectacular 的 extend_schema 裝飾器
    """
    return extend_schema(
        tags=[view_obj],
        summary=f"註銷/刪除{view_obj}",
        description=f"用戶可註銷/刪除自己的{view_obj}",
        request=request_serializer,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                description=f"驗證為本人操作後將{view_obj}進行軟刪除隱藏，狀態碼200",
                response=None,
            ),
            status.HTTP_403_FORBIDDEN: OpenApiResponse(
                description="若傳遞註銷/刪除操作的非用戶本人，則拒絕操作，狀態碼403",
                response=None,
            ),
        },
    )
