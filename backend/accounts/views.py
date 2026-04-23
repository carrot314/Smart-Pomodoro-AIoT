from typing import Any

from common.my_extend_schema import (
    check_is_active_extend_schema,
    create_object_extend_schema,
    delete_object_extend_schema,
    get_details_extend_schema,
    get_list_extend_schema,
    update_object_extend_schema,
)
from django.contrib.auth import login
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    inline_serializer,
)
from knox.models import AuthToken
from knox.views import LoginView as KnoxLoginView
from knox.views import LogoutView as KnoxLogoutView
from rest_framework import serializers, status
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.filters import UserFilter
from accounts.models import User
from accounts.serializers import UserSerializer


@extend_schema(
    tags=["賬號"],
    summary="用戶登入",
    description="使用用戶名與密碼登入，返回認證 token 與用戶資訊。",
    request=AuthTokenSerializer,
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
                    description="用戶名或密碼錯誤時返回",
                    value={"non_field_errors": ["Unable to log in with provided credentials."]},
                    response_only=True,
                ),
                OpenApiExample(
                    "無效的使用者",
                    summary="無效的使用者",
                    description="提供的帳號資訊在系統中為無效狀態（例如註銷）",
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
            "有效登入請求",
            summary="使用正確帳號密碼登入",
            description="用戶登入",
            value={"username": "admin2", "password": "123456"},
            request_only=True,
        ),
    ],
)
class LoginView(KnoxLoginView):
    """
    處理使用者登入驗證的 API 視圖。
    繼承自 Knox 的 LoginView，提供基於 Token 的身份驗證機制。
    支援錯誤重試與清理過多過期 Token。
    """

    permission_classes = [AllowAny]

    def post(self, request: Request, format: str | None = None) -> Response:
        """
        處理 POST 請求進行使用者登入。

        Args:
            request (Request): 包含 username 與 password 的 HTTP 請求。
            format (str | None, optional): 請求格式。預設為 None。

        Returns:
            Response: 包含 token、過期時間以及使用者詳細資訊的 JSON 響應。
        """
        serializer = AuthTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 取得 validated_data，解決 basedpyright 認為可能為 empty 或 None 的問題
        validated_data = getattr(serializer, "validated_data", {})
        user = validated_data.get("user")
        if not user:
            return Response(data={"error": "無效的使用者"}, status=status.HTTP_400_BAD_REQUEST)

        login(self.request, user)
        max_retry = 5  # 避免死循環
        retry_count = 0
        response = None

        while retry_count < max_retry:
            response = super().post(request)

            # 安全讀取 response.data 解決 Literal['error'] in Unknown | None
            response_data = getattr(response, "data", {})
            if isinstance(response_data, dict) and "error" in response_data:
                if response_data["error"] == "Maximum amount of tokens allowed per user exceeded.":
                    tokens = AuthToken.objects.filter(user=user).order_by("created")
                    first_token = tokens.first()
                    if first_token:
                        first_token.delete()
                    retry_count += 1
                    continue
                return response
            break

        if response is None or retry_count >= max_retry:
            return Response(data={"error": "登入失敗，請重試"}, status=status.HTTP_400_BAD_REQUEST)

        user_data = UserSerializer(user).data
        final_data = getattr(response, "data", {})
        if isinstance(final_data, dict):
            final_data.update({"user": user_data})

        return response


@extend_schema(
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
class LogoutView(KnoxLogoutView):
    """
    處理使用者登出的 API 視圖。
    繼承自 Knox 的 LogoutView，用於註銷並刪除當前使用的 Token。
    """

    pass


@create_object_extend_schema(
    request_serializer=UserSerializer(create_and_update=True),
    response_serializer=inline_serializer(
        name="註冊成功回應",
        fields={
            "user": UserSerializer(),
            "token": serializers.CharField(),
        },
    ),
    view_obj="賬號",
    need_permissions=False,
)
class UserRegister(APIView):
    """
    處理新使用者註冊的 API 視圖。
    接收使用者資訊，創建帳號並自動簽發初始登入 Token。
    """

    permission_classes = (AllowAny,)

    def post(self, request: Request) -> Response:
        """
        處理 POST 請求進行帳號建立。

        Args:
            request (Request): 包含註冊資訊 (如 user_id, password, email) 的請求對象。

        Returns:
            Response: 成功時回傳 201 Created 與 Token；失敗時回傳 400 Bad Request。
        """
        # 1. 直接吃 request.data，這是一個乾淨的 JSON 字典！
        # 裡面會長這樣: {"user_id": "test", "password": "123", "profile_picture_id": 5}
        user_serializer = UserSerializer(data=request.data, create_and_update=True)

        if user_serializer.is_valid():
            user = user_serializer.save()
            token_instance = AuthToken.objects.create(user=user)
            token = token_instance[1]  # type: ignore

            # 回傳時，使用預設的 Serializer (不要加 create_and_update=True)
            # 這樣前端就能直接拿到包含圖片 URL 的完整字典！
            return Response(
                data={"user": UserSerializer(user).data, "token": token},
                status=status.HTTP_201_CREATED,
            )
        return Response(data=user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserList(APIView):
    """
    提供取得系統中所有使用者列表的 API 視圖。
    具備分頁 (Pagination) 與欄位過濾 (Filtering) 功能。
    """

    permission_classes = [AllowAny]

    @get_list_extend_schema(
        view_obj="賬號",
        response_serializer=UserSerializer(many=True, short_user_info=True),
        ordering_fields=None,  # 如果需要排序可以填 ["username", "user_id"] 等
        extra_parameters=[
            OpenApiParameter(
                name="username",
                type=str,
                location=OpenApiParameter.QUERY,
                description="依 username 過濾",
                required=False,
            ),
            OpenApiParameter(
                name="user_id",
                type=str,
                location=OpenApiParameter.QUERY,
                description="依 user_id 過濾",
                required=False,
            ),
            OpenApiParameter(
                name="email",
                type=str,
                location=OpenApiParameter.QUERY,
                description="依 email 過濾",
                required=False,
            ),
        ],
    )
    def get(self, request: Request) -> Response:
        """
        處理 GET 請求，取得分頁後的使用者清單。

        Args:
            request (Request): 包含可選的 Query Params (如 username, user_id, page_size)。

        Returns:
            Response: 返回標準化結構的陣列列表，包含總條數等分頁資訊。
        """
        users = User.objects.all()
        # self.request 通常被識別回 HttpRequest，這裡改用 DRF 的 request.query_params
        filtered_users = UserFilter(request.query_params, queryset=users).qs

        paginator = PageNumberPagination()
        page_size = request.query_params.get("page_size", None)
        if page_size:
            try:
                page_size_int = int(page_size)
                if page_size_int > 0:
                    paginator.page_size = page_size_int
            except (ValueError, TypeError):
                pass  # 忽略無效的 page_size 值，使用預設分頁大小
        result_page = paginator.paginate_queryset(filtered_users, request)

        user_serializer = UserSerializer(result_page, many=True, short_user_info=True)
        return paginator.get_paginated_response(user_serializer.data)


class UserDetail(APIView):
    """
    處理單一使用者詳細資訊的查詢、更新及刪除的 API 視圖。
    """

    def get_permissions(self) -> list[Any]:
        """
        動態配置權限：允許所有人查詢 (GET)，其餘操作需套用預設認證。
        """
        if self.request.method == "GET":
            return [AllowAny()]
        return super().get_permissions()

    @get_details_extend_schema(
        response_serializer=UserSerializer, view_obj="賬號", key=("user_id", str)
    )
    def get(self, request: Request, user_id: str) -> Response:
        """
        取得特定使用者的詳細資料。

        Args:
            request (Request): HTTP GET 請求。
            user_id (str): 使用者的唯一標識符號。

        Returns:
            Response: 特定使用者的詳細層級資料 (JSON)。
        """
        user = get_object_or_404(User, pk=user_id)
        # 移除未定義的 from_user_views
        user_serializer = UserSerializer(user)
        return Response(data=user_serializer.data, status=status.HTTP_200_OK)

    @update_object_extend_schema(
        # 更新時也是直接用 UserSerializer
        request_serializer=UserSerializer(create_and_update=True),
        response_serializer=UserSerializer(),
        view_obj="賬號",
        need_permissions=True,
        setid="user_id",
    )
    def put(self, request: Request, user_id: str) -> Response:
        """
        更新特定使用者的詳細資料 (此操作權限受限於本人或系統管理員)。

        Args:
            request (Request): 包含要更新的屬性資料(如密碼、頭圖)的請求。
            user_id (str): 使用者的唯一標識符號。

        Returns:
            Response: 成功回傳 200 及更新後的資料，失敗回傳 400 錯誤詳情，無權限回傳 403。
        """
        user = get_object_or_404(User, pk=user_id)

        # 解決 AbstractBaseUser 沒有 is_staff 屬性的檢查警告
        is_staff = getattr(request.user, "is_staff", False)
        if request.user == user or is_staff:
            # 直接把前端傳來的 JSON (request.data) 丟給 Serializer
            user_serializer = UserSerializer(
                instance=user,
                data=request.data,
                partial=True,
                create_and_update=True,  # 確保使用寫入模式
            )
            if user_serializer.is_valid():
                user_serializer.save()

                # 回傳完整的資料 (包含更新後的 URL)
                return Response(data=UserSerializer(user).data, status=status.HTTP_200_OK)
            else:
                return Response(user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response(status=status.HTTP_403_FORBIDDEN)

    @delete_object_extend_schema(view_obj="賬號", setid="user_id")
    def delete(self, request: Request, user_id: str) -> Response:
        """
        對特定使用者進行軟刪除 (標記為非活躍狀態)。操作權限受限於本人或管理員。

        Args:
            request (Request): HTTP DELETE 請求。
            user_id (str): 使用者的唯一標識符號。

        Returns:
            Response: 成功回傳 200，無權限回傳 403。
        """
        user = get_object_or_404(User, pk=user_id)

        is_staff = getattr(request.user, "is_staff", False)
        if request.user == user or is_staff:  # 建議讓管理員也能刪除
            user.is_active = False
            user.save()
            return Response(status=status.HTTP_200_OK)
        else:
            return Response(status=status.HTTP_403_FORBIDDEN)


class UserIsActive(APIView):
    """
    提供檢查指定 user_id 或 email 是否可用的驗證 API 視圖。
    """

    permission_classes = [AllowAny]

    @check_is_active_extend_schema(view_obj="賬號", check=("user_id 或 email", "user_id_or_email"))
    def get(self, request: Request, user_id_or_email: str) -> Response:
        """
        檢查指定的帳號識別碼 (Email 或 user_id) 是否存在且狀態為活躍中。

        Args:
            request (Request): HTTP GET 請求。
            user_id_or_email (str): 欲驗證的字串 (自動根據是否含 @ 區分 Email)。

        Returns:
            Response: 若存在且活躍回傳 200，否則回傳 403。
        """
        if "@" in user_id_or_email:
            user = get_object_or_404(User, email=user_id_or_email)
        else:
            user = get_object_or_404(User, user_id=user_id_or_email)
        if user.is_active:
            return Response(status=status.HTTP_200_OK)
        return Response(status=status.HTTP_403_FORBIDDEN)

class ForgotPasswordView(APIView):
    """
    處理使用者忘記密碼請求的 API 視圖。
    """

    permission_classes = [AllowAny]

    @extend_schema(
        tags=["賬號"],
        summary="忘記密碼",
        description="提交註冊時使用的 Email，系統將發送重設密碼連結（目前為模擬回應）。",
        request=inline_serializer(
            name="忘記密碼請求",
            fields={
                "email": serializers.EmailField(),
            },
        ),
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=inline_serializer(
                    name="忘記密碼成功回應",
                    fields={
                        "message": serializers.CharField(),
                    },
                ),
                description="重設指令發送成功訊息",
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(description="Email 格式錯誤"),
        },
    )
    def post(self, request: Request) -> Response:
        """
        處理 POST 請求，發送重設密碼資訊。

        Args:
            request (Request): 包含 email 的請求。

        Returns:
            Response: 成功回傳 200 與提示訊息。
        """
        email = request.data.get("email")
        if not email:
            return Response(data={"error": "請提供 Email"}, status=status.HTTP_400_BAD_REQUEST)

        # TODO: 整合 SMTP 發送真實郵件
        return Response(data={"message": "重設密碼連結已寄出"}, status=status.HTTP_200_OK)
