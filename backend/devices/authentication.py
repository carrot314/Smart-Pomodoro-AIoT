"""設備認證模組

提供基於 X-Device-ID / X-Device-Key HTTP Header 的 DRF 認證後端，
供 ESP32 等硬體設備在呼叫 REST API 時進行身份驗證。

認證成功後：
  - ``request.user`` 會被設為該設備的擁有者 (``device.owner``)
  - ``request.auth`` 會被設為該設備的 ``Device`` 實例
"""

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.request import Request

from accounts.models import User
from devices.models import Device


class DeviceKeyAuthentication(BaseAuthentication):
    """基於設備 Key 的 DRF 認證後端。

    ESP32 在送出 HTTP 請求時需包含以下兩個 Header：
      - ``X-Device-ID``: 設備的芯片 ID
      - ``X-Device-Key``: 設備在註冊時領取的認證 Token

    驗證步驟：
      1. 從 Header 中提取 ID 與 Key。
      2. 查詢資料庫，確認 ID + Key 匹配且設備處於啟用狀態。
      3. 回傳 ``(device.owner, device)``。

    若任一步驟失敗，將拋出 ``AuthenticationFailed`` 異常。
    若 Header 不存在，回傳 ``None`` 以讓 DRF 嘗試下一個認證後端。
    """

    DEVICE_ID_HEADER = "X-Device-ID"
    DEVICE_KEY_HEADER = "X-Device-Key"

    def authenticate(
        self, request: Request
    ) -> tuple[User, Device] | None:
        """執行設備認證。

        Args:
            request (Request): DRF 的請求物件。

        Returns:
            tuple[User, Device] | None:
                認證成功時回傳 (user, device)；
                Header 不存在時回傳 None（交由下個後端處理）。

        Raises:
            AuthenticationFailed: 若 ID/Key 不匹配或設備未啟用。
        """
        # print(dict(request.data))
        device_id = request.headers.get(self.DEVICE_ID_HEADER)
        device_key = request.headers.get(self.DEVICE_KEY_HEADER)

        # 若兩個 Header 都沒給，代表這不是設備發的請求，
        # 回傳 None 讓 DRF 嘗試其他認證方式（如 Knox Token）。
        if not device_id and not device_key:
            return None

        # 有給但不完整，屬於明確的錯誤
        if not device_id or not device_key:
            raise AuthenticationFailed(
                "缺少必要的認證 Header (X-Device-ID 與 X-Device-Key)。"
            )

        try:
            device = Device.objects.select_related("owner").get(
                id=device_id,
                key=device_key,
                is_active=True,
            )
        except Device.DoesNotExist:
            raise AuthenticationFailed(
                "設備認證失敗：無效的 ID 或 Key，或設備未啟用。"
            )

        return (device.owner, device)

    def authenticate_header(self, request: Request) -> str:  # type: ignore[override]
        """回傳 WWW-Authenticate 標頭值。

        當認證失敗時，DRF 會在 401 回應中附上此標頭，
        告知客戶端所需的認證方案。

        Args:
            request (Request): DRF 的請求物件。

        Returns:
            str: 認證方案名稱。
        """
        return "DeviceKey"
