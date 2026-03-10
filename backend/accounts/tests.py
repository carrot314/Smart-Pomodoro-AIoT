from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from filesmanage.models import ImageFile
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User


class UserAccountAPITests(APITestCase):
    def setUp(self):
        # 準備一張模擬的圖片給 filesmanage 存
        small_gif = (
            b"\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x00\x00\x00\x21\xf9\x04"
            b"\x01\x0a\x00\x01\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02"
            b"\x02\x4c\x01\x00\x3b"
        )
        self.uploaded_image = SimpleUploadedFile(
            name="test_avatar.gif", content=small_gif, content_type="image/gif"
        )
        self.image_file = ImageFile.objects.create(file=self.uploaded_image)

        self.register_url = reverse("accounts:register")
        self.login_url = reverse("accounts:login")
        # 稍早你在 UserSerializer.__init__ 中拔除了 username，但在 Django AbstractUser 原理上，username 是 REQUIRED_FIELDS 或 USERNAME_FIELD。
        # 如果你不傳 username，serializer 就會報錯 (除非你在 backend 端做了特殊處理)
        # 看看我們剛剛看 serializers 時的寫法：我們讓 validated_data.get('username') 如果沒有就補上 user_id。
        # 那我們為什麼還會報錯？印出來看看：
        self.user_data = {
            "user_id": "testusr123",
            "username": "testusr123",  # 補上 username, 以防 DRF 的 Required Validator 先把要求擋下來
            "password": "strongpassword",
            "email": "test@test.com",
        }

    def test_user_registration_and_login_and_update(self):
        # 1. 測試註冊
        response = self.client.post(self.register_url, self.user_data, format="json")
        # 加上詳細錯誤印出讓我們 debug
        if response.status_code != status.HTTP_201_CREATED:
            print("Register failed with:", response.data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("token", response.data)
        self.assertEqual(response.data["user"]["user_id"], "testusr123")
        # 註冊時尚未綁定頭圖
        self.assertIsNone(response.data["user"].get("profile_picture"))

        # 2. 測試登入
        login_data = {"username": "testusr123", "password": "strongpassword"}
        login_response = self.client.post(self.login_url, login_data, format="json")
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        # 取得登入後的 Token，並設定 Auth Header
        token = login_response.data["token"]
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token)

        # 3. 測試取得自身詳細資訊 (GET)
        detail_url = reverse("accounts:user-detail", args=["testusr123"])
        get_response = self.client.get(detail_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)

        # 4. 測試修改個人資訊與綁定頭圖 (PUT)
        update_data = {
            "email": "new.email@test.com",
            # 將方才存入的 ImageFile ID 當作 profile_picture_id 傳去綁定
            "profile_picture_id": self.image_file.pk,
        }
        update_response = self.client.put(detail_url, update_data, format="json")
        if update_response.status_code != status.HTTP_200_OK:
            print("Update failed with:", update_response.data)

        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        # 成功更新信箱
        self.assertEqual(update_response.data["email"], "new.email@test.com")
        # 頭圖現在不應該是 null，而是對應的圖片 URL
        self.assertIsNotNone(update_response.data["profile_picture"])
        self.assertIn("test_avatar", update_response.data["profile_picture"])

        # 5. 確保資料庫真的被更新
        user_in_db = User.objects.get(user_id="testusr123")
        self.assertEqual(user_in_db.profile_picture.pk, self.image_file.pk)
