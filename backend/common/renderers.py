# common/renderers.py
from typing import Any

from rest_framework.renderers import JSONRenderer


class CustomJSONRenderer(JSONRenderer):
    def render(
        self,
        data: Any,
        accepted_media_type: str | None = None,
        renderer_context: dict[str, Any] | None = None,
    ) -> bytes:
        response = renderer_context.get("response") if renderer_context else None
        if response is not None:
            status_code = response.status_code
            # 避免重複加 code
            if isinstance(data, dict) and "code" not in data:
                data = dict(data)  # copy，避免修改原物件
                data["code"] = status_code
        return super().render(data, accepted_media_type, renderer_context)
