from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .docs import PomodoroSchema, PomodoroWsSchema, TagSchema
from .filters import PomodoroFilter
from .models import Pomodoro, Tag
from .serializers import (
    PomodoroCreateSerializer,
    PomodoroListSerializer,
    PomodoroSerializer,
    TagSerializer,
)


@PomodoroSchema.pomodoro_viewset_schema
class PomodoroView(viewsets.ModelViewSet):
    """番茄鐘紀錄管理的 CRUD ViewSet，讀取操作免認證，寫入操作需登入。"""

    queryset = Pomodoro.objects.all()
    serializer_class = PomodoroSerializer
    filterset_class = PomodoroFilter

    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_serializer_class(self) -> type[PomodoroCreateSerializer | PomodoroSerializer]:  # type: ignore[override]
        """根據請求方法動態切換使用的 Serializer

        若是 `create` 操作（ POST），則使用包含新增邏輯的 PomodoroCreateSerializer，
        否則僅使用一般展示資料的 PomodoroSerializer。

        Returns:
            type[PomodoroCreateSerializer | PomodoroSerializer]: 要使用的序列化器類別。
        """
        serializer_action_map = {
            "create": PomodoroCreateSerializer,
            "list": PomodoroListSerializer,
        }

        # 根據目前的 action 取得對應的類別，若找不到則回傳預設的 self.serializer_class
        return serializer_action_map.get(self.action, self.serializer_class)

    def perform_create(self, serializer: PomodoroCreateSerializer) -> None:
        """攔截存檔動作，並強制把 owner 綁定為當前登入的使用者

        Args:
            serializer (PomodoroCreateSerializer): 要進行存檔動作的序列化器。

        Returns:
            None
        """
        serializer.save(user=self.request.user)


@TagSchema.tag_viewset_schema
class TagView(viewsets.ModelViewSet):
    """標籤管理的 CRUD ViewSet，讀取操作免認證，寫入操作需登入。"""

    queryset = Tag.objects.all()
    serializer_class = TagSerializer

    permission_classes = [IsAuthenticatedOrReadOnly]


class PomodoroTimerWsDoc(APIView):
    """【純文件用】番茄鐘 WebSocket 協議說明

    此 View 不會處理任何真實請求，僅用於在 Swagger UI 中展示
    ``ws://`` 端點的連線說明與資料結構。
    """

    @PomodoroWsSchema.pomodoro_timer_ws_schema
    def get(self, request: Request) -> Response:  # pragma: no cover
        """產生 Swagger API 文件

        這個端點永遠不會被實際請求，
        僅作為 drf-spectacular 在產生文檔時讀取結構使用。

        Args:
            request (Request): Django REST Framework 的請求物件。

        Returns:
            Response: 空的 Response 物件。
        """
        return Response()
