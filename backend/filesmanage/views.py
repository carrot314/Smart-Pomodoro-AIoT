import io

from common.my_extend_schema import (
    create_object_extend_schema,
)
from django.core.files.base import ContentFile
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    inline_serializer,
)
from PIL import Image
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from filesmanage.handlers import ImageHandler
from filesmanage.models import ImageFile
from filesmanage.serializers import ImageFileSerializer


class ImageFileView(APIView):

    DEFAULT_SIZES = {
        "USER_PROFILE": (400, 400),
        "BLOG_HERO": (1920, 1920),
    }

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return super().get_permissions()

    @extend_schema(
        tags=["圖片"],
        summary="查詢圖片列表",
        description="獲得所有已上傳的圖片清單（不含分頁）",
        responses={status.HTTP_200_OK: ImageFileSerializer(many=True)},
    )
    def get(self, request: Request):
        images = ImageFile.objects.all()
        serializer = ImageFileSerializer(images, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @create_object_extend_schema(
        upload=True,
        view_obj="圖片",
        request_serializer=inline_serializer(
            name="收到圖片",
            fields={
                "files": serializers.ListField(
                    child=serializers.FileField(), help_text="要上傳的圖片，可以多張"
                ),
                "purpose": serializers.CharField(
                    help_text="上傳圖片的用途。可選值：'USER_PROFILE', 'BLOG_HERO'"
                ),
            },
        ),
        response_serializer=inline_serializer(
            name="回傳圖片信息",
            fields={
                "images_urls": serializers.ListField(
                    child=serializers.URLField(),  # 這裡應該是 URLField, 之前的定義是 IntegerField
                    help_text="成功保存的圖片的url列表",
                ),
                "images_pk": serializers.ListField(  # 新增 images_pk
                    child=serializers.IntegerField(),
                    help_text="成功保存的圖片的主鍵列表",
                ),
                "errors": serializers.ListField(
                    child=serializers.CharField(),
                    required=False,
                    help_text="失敗時的錯誤信息",
                ),
            },
        ),
        need_permissions=True,
    )
    def post(self, request: Request):
        # 解決 basedpyright 認為 request.FILES/data 可能是 type[Empty] 的類型警告
        files = getattr(request, "FILES", None)
        images = files.getlist("files") if files else []

        req_data = getattr(request, "data", {})
        purpose = (
            str(req_data.get("purpose", "")).upper()
            if isinstance(req_data, dict)
            else ""
        )
        if purpose in self.DEFAULT_SIZES:
            size = self.DEFAULT_SIZES[purpose]
        else:
            size = self.DEFAULT_SIZES["USER_PROFILE"]
        images_urls = []
        images_pk = []  # 新增列表
        errors = []
        ih = ImageHandler()
        for image in images:
            # print("we get image")
            try:
                ih.validate_file(file=image, allow_size=size)
                pk, url, _ = ih.only_save_once(file=image)  # 獲取 pk
                images_urls.append(url)
                images_pk.append(pk)  # 添加 pk
            except ValueError as e:
                if str(e).startswith("e3"):
                    # 1. 打開並縮圖
                    img = Image.open(image)

                    # 記下原本的圖片格式 (如果沒有就預設為 JPEG)
                    # 注意：thumbnail 不會改變原圖的 format 屬性，但存檔時需要用到
                    img_format = img.format if img.format else "JPEG"

                    img.thumbnail(size=size)

                    # 2. 建立一個在記憶體中的虛擬二進位緩衝區
                    buffer = io.BytesIO()

                    # 3. 將縮小後的圖片「存」進這個緩衝區裡，而不是實體硬碟
                    img.save(buffer, format=img_format)

                    # 4. 把緩衝區的內容包裝成 Django 認識的 ContentFile
                    original_name = getattr(image, "name", "resized_image.jpg")
                    resized_file = ContentFile(buffer.getvalue(), name=original_name)

                    # 5. 將這個新的、存在記憶體中的 Django 檔案物件交給你的 handler
                    pk, url, _ = ih.only_save_once(file=resized_file)

                    images_urls.append(url)
                    images_pk.append(pk)
                else:
                    images_urls.append("")
                errors.append(str(e))
        # return image_pk
        data = {"images_urls": images_urls, "images_pk": images_pk}  # 返回 pk
        if errors:
            data["errors"] = errors
        return Response(
            data=data,
            status=(
                status.HTTP_201_CREATED if images_urls else status.HTTP_400_BAD_REQUEST
            ),
        )

    @extend_schema(
        tags=["圖片"],
        summary="刪除多張圖片",
        description="透過 URL 參數傳入要刪除的圖片 ID，使用逗號分隔",
        # 這裡改用 OpenApiParameter，文件會顯示這是一個 Query 參數
        parameters=[
            OpenApiParameter(
                name="ids",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description="要刪除的圖片 ID，以逗號分隔 (例如: 1,2,3)",
                required=True,
            )
        ],
        responses={
            status.HTTP_204_NO_CONTENT: OpenApiResponse(description="刪除成功"),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(description="參數格式錯誤"),
        },
    )
    def delete(self, request: Request):
        ids_str = request.query_params.get("ids")
        if not ids_str:
            return Response(
                {"detail": "請提供 ids 參數"}, status=status.HTTP_400_BAD_REQUEST
            )

        # 2. 簡單的防呆：把字串轉成整數列表，並過濾掉非數字的髒資料
        try:
            # 將 "1,2,3" 轉換成 [1, 2, 3]
            images_id = [int(i) for i in ids_str.split(",") if i.strip().isdigit()]
        except ValueError:
            return Response(
                {"detail": "ID 格式錯誤"}, status=status.HTTP_400_BAD_REQUEST
            )
        if not images_id:
            return Response(status=status.HTTP_204_NO_CONTENT)
        # 批量查詢
        d_images = ImageFile.objects.filter(pk__in=images_id)

        if d_images.count() != len(set(images_id)):
            return Response({"message": "圖片找不到"}, status=status.HTTP_404_NOT_FOUND)
        d_images.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)
