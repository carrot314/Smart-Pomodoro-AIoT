import calendar
from datetime import date, datetime

from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from devices.authentication import DeviceKeyAuthentication

from .docs import (
    DeviceUploadPomodoroSchema,
    PomodoroSchema,
    PomodoroWsSchema,
    TagSchema,
)
from .filters import PomodoroFilter, TagFilter
from .models import EndReason, Pomodoro, Tag, TagCooccurrence
from .serializers import (
    PomodoroCreateSerializer,
    PomodoroListSerializer,
    PomodoroSerializer,
    TagSerializer,
    TagStatsSerializer,
)
from .services import rebuild_user_stats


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
    filterset_class = TagFilter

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


@DeviceUploadPomodoroSchema.device_upload_schema
class DeviceUploadPomodoroView(APIView):
    """ESP32 設備專用的番茄鐘記錄上傳 API。

    透過 ``X-Device-ID`` 與 ``X-Device-Key`` Header 進行設備認證，
    認證成功後 ``request.user`` 為設備擁有者，``request.auth`` 為 Device 實例。

    沿用 ``PomodoroCreateSerializer`` 進行資料驗證與建立，
    ``user`` 與 ``device`` 欄位由 View 自動填入，ESP32 無需提供。

    Request Body（JSON）範例::

        {
            "start_time": "2026-04-14T10:00:00+08:00",
            "end_time": "2026-04-14T10:25:00+08:00",
            "is_completed": true,
            "history": [
                {"time": 1744596000.0, "change": [0, 1], "msg": "開始專注"},
                {"time": 1744597500.0, "change": [1, 0], "msg": "自然結束"}
            ],
            "tags": ["專注", "學習"]
        }
    """

    authentication_classes = [DeviceKeyAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        """接收 ESP32 上傳的番茄鐘完整記錄。

        Args:
            request (Request): DRF 請求物件。
                - ``request.user``: 設備擁有者 (User)。
                - ``request.auth``: 設備實例 (Device)。

        Returns:
            Response: 建立成功回傳 201 與記錄資料；
                驗證失敗回傳 400 與錯誤訊息。
        """
        from datetime import UTC, datetime
        from typing import Any

        # 將 API 收到的 JSON 資料轉換為可變的字典
        data: dict[str, Any] = dict(request.data)  # type: ignore[arg-type]

        # MicroPython 時間戳是從 2000-01-01 開始，標準 Unix 紀元是 1970-01-01
        # 因 ESP32 的 RTC 接收了包含當地時區 (Local Time) 的時間同步，
        # 計算實際的標準 UTC Unix 紀元需要先減去這個時區偏移量。
        from django.utils.timezone import localtime

        local_now = localtime()
        utcoffset = local_now.utcoffset()
        tz_offset = utcoffset.total_seconds() if utcoffset is not None else 0
        epoch_offset = 946684800 - int(tz_offset)

        # 將 start_time 從 MP 紀元轉換為 DRF 支援的 ISO 字串
        if "start_time" in data and isinstance(data["start_time"], (int, float)):
            unix_time = data["start_time"] + epoch_offset
            dt = datetime.fromtimestamp(unix_time, tz=UTC)
            data["start_time"] = dt.isoformat()

        # history 內的時間戳轉換為標準 Unix 紀元
        if "history" in data and isinstance(data["history"], list):
            for item in data["history"]:
                if "time" in item and isinstance(item["time"], (int, float)):
                    item["time"] += epoch_offset

        # 如果連線當下是結束，通常以最後一個歷史紀錄當作 end_time
        if "end_time" not in data and "history" in data and data["history"]:
            last_history_time = data["history"][-1].get("time")
            if last_history_time:
                # 這裡已經被轉換過，直接使用
                dt_end = datetime.fromtimestamp(last_history_time, tz=UTC)
                data["end_time"] = dt_end.isoformat()

        serializer = PomodoroCreateSerializer(data=data)

        if not serializer.is_valid():
            print(f"DEBUG: DeviceUploadPomodoroView 序列化失敗: {serializer.errors}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        serializer.save(user=request.user, device=request.auth,end_reason=EndReason.COMPLETED)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


# ── 儀表板統計 API ──────────────────────────────────────────────────


class TagStatsView(APIView):
    """標籤統計 API。

    回傳所有標籤的出現次數，以及與各標籤共現次數最多的前 10 個標籤。
    使用 2 次 DB query 完成資料組裝，避免 N+1 查詢問題。
    """

    permission_classes = [IsAuthenticated]

    @TagSchema.stats_schema
    def get(self, request: Request) -> Response:
        """取得所有標籤的統計資料。

        Returns:
            Response: 標籤統計列表，每筆包含：
                - id, name: 標籤基本資訊
                - occurrence_count: 出現在多少個番茄鐘中
                - top_cooccurrences: 共現次數最多的前 10 個標籤
        """
        from collections import defaultdict

        from django.db.models import Count, Q

        # Query 1：取得所有 tag 並標註出現次數與完成次數
        tags = list(
            Tag.objects.annotate(
                occurrence_count=Count("pomodoro", distinct=True),
                completed_count=Count(
                    "pomodoro",
                    filter=Q(pomodoro__is_completed=True),
                    distinct=True,
                ),
            ).order_by("name")
        )
        tag_ids = [t.pk for t in tags]

        # Query 2：一次撈出所有涉及這些 tag 的共現紀錄
        cooccurrences = TagCooccurrence.objects.filter(
            Q(tag_a_id__in=tag_ids) | Q(tag_b_id__in=tag_ids)
        ).select_related("tag_a", "tag_b").order_by("-count")

        # 在 Python 層分組：每個 tag_id → 已排序的共現列表（取前 10）
        cooccurrence_map: dict[int, list[dict]] = defaultdict(list)
        for record in cooccurrences:
            a_id, b_id = record.tag_a_id, record.tag_b_id  # type: ignore[attr-defined]
            item_for_a = {
                "tag_id": b_id,
                "tag_name": record.tag_b.name,
                "count": record.count,
            }
            item_for_b = {
                "tag_id": a_id,
                "tag_name": record.tag_a.name,
                "count": record.count,
            }
            # 因已按 -count 排序，直接 append；最後截斷至 10 筆即可
            if len(cooccurrence_map[a_id]) < 10:
                cooccurrence_map[a_id].append(item_for_a)
            if len(cooccurrence_map[b_id]) < 10:
                cooccurrence_map[b_id].append(item_for_b)

        serializer = TagStatsSerializer(
            tags,
            many=True,
            context={"cooccurrence_map": dict(cooccurrence_map)},
        )
        return Response(serializer.data)


class PomodoroSummaryView(APIView):
    """番茄鐘時間區間統計摘要。

    回傳指定起訖日期內的總專注分鐘數與完成番茄鐘個數。
    """

    permission_classes = [IsAuthenticated]

    @PomodoroSchema.summary_schema
    def get(self, request: Request) -> Response:
        """取得指定時間區間內的專注分鐘總計與完成番茄鐘個數。

        Query Params:
            start_date (str): 起始日期 (YYYY-MM-DD)，選填，預設為今天。
            end_date (str): 結束日期 (YYYY-MM-DD)，選填，預設為今天。

        Returns:
            Response: { focus_minutes, completed_count }
        """
        from .history_utils import compute_stats

        today = date.today()
        try:
            start_date = (
                datetime.strptime(request.query_params["start_date"], "%Y-%m-%d").date()
                if "start_date" in request.query_params
                else today
            )
            end_date = (
                datetime.strptime(request.query_params["end_date"], "%Y-%m-%d").date()
                if "end_date" in request.query_params
                else today
            )
        except ValueError:
            return Response(
                {"detail": "日期格式錯誤，請使用 YYYY-MM-DD"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        pomodoros = Pomodoro.objects.filter(
            user=request.user,
            start_time__date__gte=start_date,
            start_time__date__lte=end_date,
        )

        total_focus = 0.0
        completed_count = 0
        for p in pomodoros:
            stats = compute_stats(p.history or [])
            total_focus += stats["focus_minutes"]
            if p.is_completed:
                completed_count += 1

        return Response({
            "focus_minutes": round(total_focus, 2),
            "completed_count": completed_count,
        })


class PomodoroStreakView(APIView):
    """番茄鐘生涯統計（連續天數 / 歷史最高 / 總時長）。

    直接讀取 User 資料表中維護的統計欄位，不重新掃描所有番茄鐘。
    """

    permission_classes = [IsAuthenticated]

    @PomodoroSchema.streak_schema
    def get(self, request: Request) -> Response:
        """取得當前使用者的生涯統計欄位。

        Returns:
            Response: { total_focus_minutes, current_streak, longest_streak }
        """
        user = request.user
        today = date.today()
        last = user.last_completed_date  # type: ignore[union-attr]
        # 若上次完成日期已超過昨天，則即時歸零（不需排程）
        if last is not None and (today - last).days > 1:
            user.current_streak = 0  # type: ignore[union-attr]

        return Response({
            "total_focus_minutes": user.total_focus_minutes,  # type: ignore[union-attr]
            "current_streak": user.current_streak,  # type: ignore[union-attr]
            "longest_streak": user.longest_streak,  # type: ignore[union-attr]
        })


class PomodoroHeatmapView(APIView):
    """番茄鐘指定月份每日專注時間列表。

    回傳整個月每天的專注分鐘數（浮點數陣列），
    當天無紀錄則以 0.0 補位，供前端直接渲染熱力圖或長條圖。
    """

    permission_classes = [IsAuthenticated]

    @PomodoroSchema.heatmap_schema
    def get(self, request: Request) -> Response:
        """取得指定月份每一天的專注分鐘數。

        Query Params:
            year (int): 年份，選填，預設為當年。
            month (int): 月份（1~12），選填，預設為當月。

        Returns:
            Response: list[float]
        """
        from .history_utils import compute_stats

        today = date.today()
        try:
            year = int(request.query_params.get("year", today.year))
            month = int(request.query_params.get("month", today.month))
            if not (1 <= month <= 12):
                raise ValueError
        except ValueError:
            return Response(
                {"detail": "year/month 格式錯誤，month 需為 1~12 的整數"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        pomodoros = Pomodoro.objects.filter(
            user=request.user,
            start_time__year=year,
            start_time__month=month,
        )

        daily: dict[date, float] = {}
        for p in pomodoros:
            day = p.start_time.astimezone().date()
            stats = compute_stats(p.history or [])
            daily[day] = round(daily.get(day, 0.0) + stats["focus_minutes"], 2)

        days_in_month = calendar.monthrange(year, month)[1]
        result = [
            daily.get(date(year, month, d), 0.0)
            for d in range(1, days_in_month + 1)
        ]
        return Response(result)


class PomodoroRebuildStatsView(APIView):
    """手動觸發生涯統計重算。

    POST 時去掃描所有 ``is_completed=True`` 的番茄鐘將統計欄位從零重算并寫回，
    適用於資料更新後手動修正絵計偏差的情況。
    """

    permission_classes = [IsAuthenticated]

    @PomodoroSchema.rebuild_stats_schema
    def post(self, request: Request) -> Response:
        """從過往番茄鐘歷史重算生涯統計。

        Returns:
            Response: 重算後的統計結果與掃描的番茄鐘數量。
        """
        result = rebuild_user_stats(request.user.pk)
        return Response(result, status=status.HTTP_200_OK)
