from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from knox.auth import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed


@database_sync_to_async
def get_user_from_knox(token_key):
    knox_auth = TokenAuthentication()
    try:
        # Knox 的 authenticate_credentials 需要 bytes 類型的 token
        user, auth_token = knox_auth.authenticate_credentials(token_key.encode("utf-8"))
        return user
    except (AuthenticationFailed, Exception):
        return AnonymousUser()


class KnoxTokenAuthMiddleware:
    """
    從查詢參數中提取 Knox Token: ws://.../?token=你的KnoxToken
    """

    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        # 如果前面的 Middleware (例如 Session) 已經識別出用戶，且不是匿名用戶，則跳過
        if scope.get("user") and not scope["user"].is_anonymous:
            return await self.inner(scope, receive, send)

        # 否則，嘗試從 Token 識別
        query_string = scope.get("query_string", b"").decode()
        query_params = dict(x.split("=") for x in query_string.split("&") if "=" in x)
        token_key = query_params.get("token")

        if token_key:
            scope["user"] = await get_user_from_knox(token_key)
        else:
            scope["user"] = AnonymousUser()

        return await self.inner(scope, receive, send)
