import json
import requests
from rest_framework import viewsets
from rest_framework.decorators import action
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

    @action(detail=True, methods=["get"], url_path="ai-report")
    def ai_report(self, request: Request, pk: str | None = None) -> Response:
        """生成當次番茄鐘的 AI 分析報告 (使用本地 Ollama LLM)"""
        pomodoro = self.get_object()
        history = pomodoro.history or []

        # 1. 基礎統計數據
        sleeping_count = sum(1 for e in history if "睡覺" in e.get("msg", ""))
        yawning_count = sum(1 for e in history if "哈欠" in e.get("msg", ""))
        no_face_count = sum(1 for e in history if "無人臉" in e.get("msg", ""))
        
        # 計算初步分數
        deduction = (sleeping_count * 10) + (yawning_count * 5) + (no_face_count * 2)
        focus_score = max(0, 100 - deduction)

        # 2. 構建 LLM Prompt
        prompt = (
            f"你是一位專業的 AI 效率管理教練。請根據以下番茄鐘專注數據，寫一段繁體中文的專業分析與建議（約 100 字）。\n"
            f"數據內容：\n"
            f"- 專注分數：{focus_score}/100\n"
            f"- 偵測到睡覺次數：{sleeping_count}\n"
            f"- 打哈欠次數：{yawning_count}\n"
            f"- 離座/人臉失蹤次數：{no_face_count}\n\n"
            f"請直接給出建議，不要說『好的』或『根據數據...』等廢話。"
        )

        recommendation = ""
        try:
            # 3. 呼叫本地 Ollama API (預設使用 llama3 模型)
            # 注意：這裡使用了同步 requests，在生產環境建議改用異步或背景任務
            ollama_url = "http://localhost:11434/api/generate"
            payload = {
                "model": "llama3", 
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": 200,
                    "temperature": 0.7
                }
            }
            response = requests.post(ollama_url, json=payload, timeout=10)
            if response.status_code == 200:
                recommendation = response.json().get("response", "").strip()
        except Exception as e:
            recommendation = f"【系統提示：本地端 LLM (Ollama) 未啟動，改由簡易規則生成建議】\n"
            if focus_score >= 80:
                recommendation += "表現不錯，繼續維持！"
            else:
                recommendation += "偵測到明顯疲勞，建議喝杯水並休息 5 分鐘。"

        return Response({
            "pomodoro_id": pomodoro.id,
            "focus_score": focus_score,
            "stats": {
                "sleeping": sleeping_count,
                "yawning": yawning_count,
                "no_face": no_face_count,
            },
            "recommendation": recommendation,
            "llm_mode": True,
            "start_time": pomodoro.start_time,
            "end_time": pomodoro.end_time,
        })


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
