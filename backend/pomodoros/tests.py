# pomodoros/tests.py
"""番茄鐘 API 測試模組

涵蓋 Tag 與 Pomodoro 的 CRUD 操作、
過濾器邏輯、權限控制以及序列化器行為的完整測試。
"""

from typing import Any

from accounts.models import User
from devices.models import Device
from django.urls import reverse
from knox.models import AuthToken
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Pomodoro, Tag


class _AuthenticatedTestBase(APITestCase):
    """需要認證的測試基底類別

    提供 setUp 自動建立測試使用者與 Knox Token，
    子類別可直接使用 `self.user` 與已設定好的 Token 認證 client。
    """

    def setUp(self) -> None:
        """建立測試用的使用者與 Knox Token 認證。"""
        self.user = User.objects.create_user(
            user_id="testuser",
            username="testuser",
            password="testpass123",
            email="test@example.com",
        )
        # Knox 的 create 回傳 (instance, token_string)
        _, self.token = AuthToken.objects.create(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token}")


# ──────────────────────────────────────────────
#  標籤 (Tag) API 測試
# ──────────────────────────────────────────────


class TagListTest(_AuthenticatedTestBase):
    """測試標籤列表 API (GET /pomodoros/tags/)"""

    def test_list_tags_empty(self) -> None:
        """無標籤時應回傳空列表。"""
        url = reverse("pomodoros:tag-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["results"], [])

    def test_list_tags_with_data(self) -> None:
        """建立標籤後應正確回傳。"""
        Tag.objects.create(name="Python")
        Tag.objects.create(name="Django")
        url = reverse("pomodoros:tag-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 2)


class TagCreateTest(_AuthenticatedTestBase):
    """測試建立標籤 API (POST /pomodoros/tags/)"""

    def test_create_tag(self) -> None:
        """登入使用者應能成功建立標籤。"""
        url = reverse("pomodoros:tag-list")
        response = self.client.post(url, {"name": "IoT"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Tag.objects.count(), 1)
        self.assertEqual(Tag.objects.first().name, "IoT")  # type: ignore[union-attr]

    def test_create_duplicate_tag(self) -> None:
        """不允許建立同名標籤。"""
        Tag.objects.create(name="IoT")
        url = reverse("pomodoros:tag-list")
        response = self.client.post(url, {"name": "IoT"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class TagDetailTest(_AuthenticatedTestBase):
    """測試標籤詳情 API (GET/PUT/DELETE /pomodoros/tags/{id}/)"""

    def setUp(self) -> None:
        super().setUp()
        self.tag = Tag.objects.create(name="Python")

    def test_retrieve_tag(self) -> None:
        """取得單一標籤詳情。"""
        url = reverse("pomodoros:tag-detail", args=[self.tag.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Python")

    def test_update_tag(self) -> None:
        """更新標籤名稱。"""
        url = reverse("pomodoros:tag-detail", args=[self.tag.pk])
        response = self.client.put(url, {"name": "Rust"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.tag.refresh_from_db()
        self.assertEqual(self.tag.name, "Rust")

    def test_delete_tag(self) -> None:
        """刪除標籤。"""
        url = reverse("pomodoros:tag-detail", args=[self.tag.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Tag.objects.count(), 0)


class TagPermissionTest(APITestCase):
    """測試標籤 API 的未認證存取權限"""

    def test_anonymous_can_list_tags(self) -> None:
        """未登入使用者也應能讀取標籤列表 (IsAuthenticatedOrReadOnly)。"""
        url = reverse("pomodoros:tag-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_anonymous_cannot_create_tag(self) -> None:
        """未登入使用者不能建立標籤。"""
        url = reverse("pomodoros:tag-list")
        response = self.client.post(url, {"name": "IoT"})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


# ──────────────────────────────────────────────
#  番茄鐘紀錄 (Pomodoro) API 測試
# ──────────────────────────────────────────────

# 建立番茄鐘用的測試資料
POMODORO_PAYLOAD: dict[str, Any] = {
    "camera": "d4e9f4a09f1c",
    "device": "a0b7652c9738",
    "start_time": "2026-03-19T08:00:00+08:00",
    "end_time": "2026-03-19T08:25:00+08:00",
    "history": [
        {
            "time": 1710892800.0,
            "change": [0, 1],
            "msg": "Start working",
            "note": "Focus mode",
        },
        {
            "time": 1710894300.0,
            "change": [1, 2],
            "msg": "Finish working",
            "note": None,
        },
    ],
    "tags": ["django", "python"],
    "summary": "測試用番茄鐘",
    "is_completed": True,
}


class PomodoroCreateTest(_AuthenticatedTestBase):
    """測試建立番茄鐘紀錄 API (POST /pomodoros/)"""

    def test_create_pomodoro(self) -> None:
        """登入使用者應成功建立一筆番茄鐘紀錄，tags 自動建立。"""
        url = reverse("pomodoros:pomodoro-list")
        response = self.client.post(url, POMODORO_PAYLOAD, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Pomodoro.objects.count(), 1)
        # 標籤應被自動建立，且回應中應包含物件列表
        self.assertEqual(Tag.objects.count(), 2)
        self.assertIsInstance(response.data["tags"], list)
        self.assertEqual(len(response.data["tags"]), 2)
        self.assertIn("id", response.data["tags"][0])
        self.assertIn("name", response.data["tags"][0])
        self.assertTrue(Tag.objects.filter(name="django").exists())
        self.assertTrue(Tag.objects.filter(name="python").exists())

    def test_create_pomodoro_auto_binds_user(self) -> None:
        """建立的紀錄應自動與當前登入使用者綁定。"""
        url = reverse("pomodoros:pomodoro-list")
        response = self.client.post(url, POMODORO_PAYLOAD, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        pomodoro = Pomodoro.objects.first()
        self.assertIsNotNone(pomodoro)
        self.assertEqual(pomodoro.user, self.user)  # type: ignore[union-attr]

    def test_create_pomodoro_with_empty_tags(self) -> None:
        """不傳 tags 時也應建立成功。"""
        url = reverse("pomodoros:pomodoro-list")
        payload = {**POMODORO_PAYLOAD, "tags": []}
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        pomodoro = Pomodoro.objects.first()
        self.assertIsNotNone(pomodoro)
        self.assertEqual(pomodoro.tags.count(), 0)  # type: ignore[union-attr]

    def test_create_pomodoro_missing_history(self) -> None:
        """缺少 history 欄位時應回傳 400。"""
        url = reverse("pomodoros:pomodoro-list")
        payload = {k: v for k, v in POMODORO_PAYLOAD.items() if k != "history"}
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class PomodoroListTest(_AuthenticatedTestBase):
    """測試番茄鐘紀錄列表 API (GET /pomodoros/)"""

    def test_list_pomodoros_empty(self) -> None:
        """無紀錄時應回傳空列表。"""
        url = reverse("pomodoros:pomodoro-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["results"], [])

    def test_list_pomodoros_with_data(self) -> None:
        """包含已建立的番茄鐘紀錄。"""
        Pomodoro.objects.create(
            user=self.user,
            history=[],
            summary="test",
        )
        url = reverse("pomodoros:pomodoro-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_list_response_uses_list_serializer(self) -> None:
        """列表回應中 tags 欄位應為物件形式（含 id 與 name）。"""
        tag = Tag.objects.create(name="Python")
        pomodoro = Pomodoro.objects.create(
            user=self.user,
            history=[],
        )
        pomodoro.tags.add(tag)
        url = reverse("pomodoros:pomodoro-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        result_tags = response.data["results"][0]["tags"]
        # PomodoroListSerializer 回傳的 tags 應包含 id 與 name
        self.assertIsInstance(result_tags, list)
        self.assertEqual(len(result_tags), 1)
        self.assertIn("id", result_tags[0])
        self.assertIn("name", result_tags[0])


class PomodoroDetailTest(_AuthenticatedTestBase):
    """測試番茄鐘紀錄詳情 API (GET /pomodoros/{id}/)"""

    def setUp(self) -> None:
        super().setUp()
        self.pomodoro = Pomodoro.objects.create(
            user=self.user,
            history=[{"time": 1.0, "change": [0, 1], "msg": None, "note": None}],
            summary="詳情測試",
        )

    def test_retrieve_pomodoro(self) -> None:
        """取得單一番茄鐘紀錄詳情。"""
        url = reverse("pomodoros:pomodoro-detail", args=[self.pomodoro.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["summary"], "詳情測試")
        # 詳情應包含物件形式標籤
        self.assertIsInstance(response.data["tags"], list)

    def test_retrieve_nonexistent_pomodoro(self) -> None:
        """查詢不存在的紀錄應回傳 404。"""
        url = reverse("pomodoros:pomodoro-detail", args=[99999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class PomodoroUpdateTest(_AuthenticatedTestBase):
    """測試番茄鐘紀錄更新 API (PUT/PATCH /pomodoros/{id}/)"""

    def setUp(self) -> None:
        super().setUp()
        self.pomodoro = Pomodoro.objects.create(
            user=self.user,
            history=[{"time": 1.0, "change": [0, 1], "msg": None, "note": None}],
            summary="原始摘要",
        )

    def test_partial_update_summary(self) -> None:
        """使用 PATCH 部分更新摘要。"""
        url = reverse("pomodoros:pomodoro-detail", args=[self.pomodoro.pk])
        response = self.client.patch(
            url,
            {
                "summary": "更新後的摘要",
                "history": [{"time": 1.0, "change": [0, 1], "msg": None, "note": None}],
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.pomodoro.refresh_from_db()
        self.assertEqual(self.pomodoro.summary, "更新後的摘要")

    def test_update_tags_via_patch(self) -> None:
        """使用 PATCH 更新標籤。"""
        url = reverse("pomodoros:pomodoro-detail", args=[self.pomodoro.pk])
        response = self.client.patch(
            url,
            {
                "tags": ["new_tag_a", "new_tag_b"],
                "history": [{"time": 1.0, "change": [0, 1], "msg": None, "note": None}],
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.pomodoro.tags.count(), 2)
        self.assertIsInstance(response.data["tags"], list)
        self.assertEqual(len(response.data["tags"]), 2)
        self.assertIn("id", response.data["tags"][0])
        self.assertTrue(Tag.objects.filter(name="new_tag_a").exists())
        self.assertTrue(Tag.objects.filter(name="new_tag_b").exists())


class PomodoroDeleteTest(_AuthenticatedTestBase):
    """測試刪除番茄鐘紀錄 API (DELETE /pomodoros/{id}/)"""

    def test_delete_pomodoro(self) -> None:
        """刪除指定紀錄。"""
        pomodoro = Pomodoro.objects.create(
            user=self.user,
            history=[],
        )
        url = reverse("pomodoros:pomodoro-detail", args=[pomodoro.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Pomodoro.objects.count(), 0)


# ──────────────────────────────────────────────
#  過濾器測試
# ──────────────────────────────────────────────


class PomodoroFilterTest(_AuthenticatedTestBase):
    """測試番茄鐘紀錄的過濾器功能"""

    def setUp(self) -> None:
        super().setUp()
        self.other_user = User.objects.create_user(
            user_id="otheruser",
            username="otheruser",
            password="pass123",
            email="other@example.com",
        )
        self.cam_device = Device.objects.create(
            id="cam-001",
            device_name="Test Camera",
            device_type="camera",
            owner=self.user,
        )
        self.p1 = Pomodoro.objects.create(
            user=self.user,
            camera=self.cam_device,
            start_time="2026-03-10T08:00:00+08:00",
            history=[],
            is_completed=True,
        )
        self.p2 = Pomodoro.objects.create(
            user=self.other_user,
            start_time="2026-03-15T10:00:00+08:00",
            history=[],
            is_completed=False,
        )

    def test_filter_by_user(self) -> None:
        """依使用者過濾。"""
        url = reverse("pomodoros:pomodoro-list")
        response = self.client.get(url, {"user": "testuser"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_filter_by_is_completed(self) -> None:
        """依完成狀態過濾。"""
        url = reverse("pomodoros:pomodoro-list")
        response = self.client.get(url, {"is_completed": "true"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data["results"]
        for r in results:
            self.assertTrue(r["is_completed"])

    def test_filter_by_date_range(self) -> None:
        """依開始時間日期範圍過濾。"""
        url = reverse("pomodoros:pomodoro-list")
        response = self.client.get(
            url,
            {
                "start_time_after": "2026-03-12",
                "start_time_before": "2026-03-20",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_filter_by_tags(self) -> None:
        """依標籤名稱過濾 (OR 邏輯)。"""
        tag_a = Tag.objects.create(name="focus")
        tag_b = Tag.objects.create(name="work")
        self.p1.tags.add(tag_a)
        self.p2.tags.add(tag_b)
        url = reverse("pomodoros:pomodoro-list")
        response = self.client.get(url, {"tags": "focus"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_filter_by_camera(self) -> None:
        """依攝影機過濾。"""
        url = reverse("pomodoros:pomodoro-list")
        response = self.client.get(url, {"camera": str(self.cam_device.id)})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)


# ──────────────────────────────────────────────
#  權限測試
# ──────────────────────────────────────────────


class PomodoroPermissionTest(APITestCase):
    """測試番茄鐘 API 的未認證存取權限 (IsAuthenticatedOrReadOnly)"""

    def test_anonymous_can_list_pomodoros(self) -> None:
        """未登入使用者應能讀取列表。"""
        url = reverse("pomodoros:pomodoro-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_anonymous_cannot_create_pomodoro(self) -> None:
        """未登入使用者不能建立番茄鐘紀錄。"""
        url = reverse("pomodoros:pomodoro-list")
        response = self.client.post(url, POMODORO_PAYLOAD, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
