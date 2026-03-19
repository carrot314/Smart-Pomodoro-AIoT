# accounts/docs.py
from common.my_extend_schema import (
    check_is_active_extend_schema,
    create_object_extend_schema,
    delete_object_extend_schema,
    get_details_extend_schema,
    get_list_extend_schema,
    update_object_extend_schema,
)
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    inline_serializer,
)
from rest_framework import serializers, status

from accounts.serializers import UserSerializer

# ──────────────────────────────────────────────
#  登入 / 登出 文件
# ──────────────────────────────────────────────


class LoginSchema:
    """用戶登入 API 的 OpenAPI 文件定義。"""

    _login_request_serializer = inline_serializer(
        name="登入請求",
        fields={
            "id_or_email": serializers.CharField(
                help_text="使用者的 user_id（僅限英文數字）或 email 地址",
            ),
            "password": serializers.CharField(help_text="使用者密碼"),
        },
    )

    login_schema = extend_schema(
        tags=["賬號"],
        summary="用戶登入",
        description=(
            "使用 user_id 或 email 搭配密碼登入，返回認證 token 與用戶資訊。\n\n"
            "- 前端傳入 `id_or_email` 欄位，後端會自動判斷是 user_id 還是 email "
            "（依據是否包含 `@` 符號），並透過 `UseridOrEmailBackend` 進行驗證。\n"
            "- `user_id` 僅允許英文字母與數字。"
        ),
        request=_login_request_serializer,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=inline_serializer(
                    name="登入成功回應",
                    fields={
                        "expiry": serializers.DateTimeField(),
                        "token": serializers.CharField(),
                        "user": UserSerializer(),
                    },
                ),
                description="登入成功，返回 token、過期時間與用戶資訊",
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                response=dict,
                description="請求資料格式錯誤或認證失敗",
                examples=[
                    OpenApiExample(
                        "登入失敗回應",
                        summary="認證失敗",
                        description="user_id / email 或密碼錯誤時返回",
                        value={"non_field_errors": ["Unable to log in with provided credentials."]},
                        response_only=True,
                    ),
                    OpenApiExample(
                        "無效的使用者",
                        summary="無效的使用者",
                        description="提供的帳號資訊在系統中為無效狀態（例如已註銷）",
                        value={"error": "無效的使用者"},
                        response_only=True,
                    ),
                    OpenApiExample(
                        "重試次數過多",
                        summary="登入失敗",
                        description="當系統自動重試清理 token 後仍無法登入時返回",
                        value={"error": "登入失敗，請重試"},
                        response_only=True,
                    ),
                ],
            ),
        },
        examples=[
            OpenApiExample(
                "使用 user_id 登入",
                summary="以 user_id 登入",
                description="傳入 user_id（僅限英文數字）與密碼",
                value={"id_or_email": "admin2", "password": "123456"},
                request_only=True,
            ),
            OpenApiExample(
                "使用 email 登入",
                summary="以 email 登入",
                description="傳入 email 與密碼",
                value={"id_or_email": "admin@example.com", "password": "123456"},
                request_only=True,
            ),
        ],
    )


class LogoutSchema:
    """用戶登出 API 的 OpenAPI 文件定義。"""

    logout_schema = extend_schema(
        tags=["賬號"],
        summary="登出",
        description="登出當前用戶，並使當前 token 失效。",
        request=None,
        responses={
            status.HTTP_204_NO_CONTENT: OpenApiResponse(response=None, description="登出成功"),
            status.HTTP_401_UNAUTHORIZED: OpenApiResponse(
                response=None, description="未授權，或 token 無效"
            ),
        },
    )


# ──────────────────────────────────────────────
#  用戶註冊 文件
# ──────────────────────────────────────────────


class RegisterSchema:
    """用戶註冊 API 的 OpenAPI 文件定義。"""

    register_schema = create_object_extend_schema(
        request_serializer=UserSerializer(create_and_update=True),
        response_serializer=inline_serializer(
            name="註冊成功回應",
            fields={
                "user": UserSerializer(create_and_update=True),
                "token": serializers.CharField(),
            },
        ),
        view_obj="賬號",
        need_permissions=False,
    )


# ──────────────────────────────────────────────
#  用戶列表 文件
# ──────────────────────────────────────────────


class UserListSchema:
    """用戶列表 API 的 OpenAPI 文件定義。"""

    user_list_schema = get_list_extend_schema(
        view_obj="賬號",
        response_serializer=UserSerializer(many=True, short_user_info=True),
        ordering_fields=None,
        operation_id="accounts_user_list",
        extra_parameters=[
            OpenApiParameter(
                name="username",
                type=str,
                location=OpenApiParameter.QUERY,
                description="依 username（顯示名稱，支援多語言）模糊過濾",
                required=False,
            ),
            OpenApiParameter(
                name="user_id",
                type=str,
                location=OpenApiParameter.QUERY,
                description="依 user_id（僅限英文數字）模糊過濾",
                required=False,
            ),
            OpenApiParameter(
                name="email",
                type=str,
                location=OpenApiParameter.QUERY,
                description="依 email 模糊過濾",
                required=False,
            ),
        ],
    )


# ──────────────────────────────────────────────
#  用戶詳情 (查詢 / 更新 / 刪除) 文件
# ──────────────────────────────────────────────


class UserDetailSchema:
    """用戶詳情 CRUD API 的 OpenAPI 文件定義。"""

    user_get_schema = get_details_extend_schema(
        response_serializer=UserSerializer,
        view_obj="賬號",
        key=("user_id", str),
        operation_id="accounts_user_detail",
    )

    user_put_schema = update_object_extend_schema(
        request_serializer=UserSerializer(create_and_update=True),
        response_serializer=UserSerializer(),
        view_obj="賬號",
        need_permissions=True,
        setid="user_id",
    )

    user_delete_schema = delete_object_extend_schema(view_obj="賬號", setid="user_id")


# ──────────────────────────────────────────────
#  用戶活躍狀態檢查 文件
# ──────────────────────────────────────────────


class UserIsActiveSchema:
    """用戶活躍狀態檢查 API 的 OpenAPI 文件定義。"""

    user_is_active_schema = check_is_active_extend_schema(
        view_obj="賬號", check=("user_id 或 email", "user_id_or_email")
    )
