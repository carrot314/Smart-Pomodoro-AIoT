"""
URL configuration for smart_pomodoro project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path
from django.views.generic import TemplateView
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)


def ping_view(request):
    """輕量健康檢查端點，供 ESP32 等設備在連線前確認伺服器存活狀態。

    不走 DRF，無需任何認證，保持最低延遲。
    回傳 200 OK 即代表 Django/ASGI 伺服器正常服務中。
    """
    return HttpResponse("OK", content_type="text/plain")

urlpatterns = [
    # NOTE: /ping/ 無需認證，供嵌入式設備（ESP32）建立 WS 前的健康確認
    path("ping/", ping_view, name="ping"),
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("filesmanage/", include("filesmanage.urls")),
    path("devices/", include("devices.urls")),
    path("pomodoros/", include("pomodoros.urls")),
]


if settings.DEBUG:
    urlpatterns += [
        path(
            "", TemplateView.as_view(template_name="index.html"), name="home"
        ),  # 連接到project_platform\static\index.html
        path("schema/", SpectacularAPIView.as_view(), name="schema"),
        path(
            "schema/swagger-ui/",
            SpectacularSwaggerView.as_view(url_name="schema"),
            name="swagger-ui",
        ),
        path(
            "schema/redoc/",
            SpectacularRedocView.as_view(url_name="schema"),
            name="redoc",
        ),
    ]
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
