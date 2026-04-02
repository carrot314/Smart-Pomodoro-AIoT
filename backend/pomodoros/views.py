from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from .docs import PomodoroSchema, TagSchema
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
            'create': PomodoroCreateSerializer,
            'list': PomodoroListSerializer,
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
