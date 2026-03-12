import os

from common.my_extend_schema import (
    create_object_extend_schema,
)
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import (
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
        "BLOG_HERO": (1920, 1080),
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
                )
            },
        ),
        response_serializer=inline_serializer(
            name="回傳圖片信息",
            fields={
                "images_urls": serializers.ListField(
                    child=serializers.URLField(), # 這裡應該是 URLField, 之前的定義是 IntegerField
                    help_text="成功保存的圖片的url列表",
                ),
                "images_pk": serializers.ListField( # 新增 images_pk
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
        images = request.FILES.getlist("files")
        purpose = str(request.data.get("purpose")).upper()
        if purpose in self.DEFAULT_SIZES:
            size = self.DEFAULT_SIZES[purpose]
        else:
            size = self.DEFAULT_SIZES["USER_PROFILE"]
        images_urls = []
        images_pk = [] # 新增列表
        errors = []
        ih = ImageHandler()
        for image in images:
            # print("we get image")
            try:
                ih.validate_file(file=image, allow_size=size)
                pk, url, _ = ih.only_save_once(file=image) # 獲取 pk
                images_urls.append(url)
                images_pk.append(pk) # 添加 pk
            except ValueError as e:
                if str(e).startswith("e3"):
                    img = Image.open(image)
                    img.thumbnail(size=size)
                    save_name = getattr(image, "name", "resized_image.jpg") or "resized_image.jpg"
                    img.save(save_name)
                    pk, url, _ = ih.only_save_once(file=image) # 獲取 pk
                    images_urls.append(url)
                    images_pk.append(pk) # 添加 pk
                else:
                    images_urls.append("")
                errors.append(str(e))
        # return image_pk
        data = {"images_urls": images_urls, "images_pk": images_pk} # 返回 pk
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
        description="傳入指定的圖片主鍵列表進行刪除",
        request=inline_serializer(
            name="刪除多張圖片",
            fields={
                "delete_images_id": serializers.ListField(
                    child=serializers.IntegerField(), help_text="要刪除的圖片主鍵列表"
                ),
            },
        ),
        responses={
            status.HTTP_204_NO_CONTENT: OpenApiResponse(description="刪除成功"),
            status.HTTP_404_NOT_FOUND: OpenApiResponse(description="圖片找不到"),
        },
    )
    def delete(self, request: Request):
        images_id = request.data.get("delete_images_id", [])
        for image in images_id:
            image_obj = get_object_or_404(ImageFile, pk=image)
            if image_obj.file and os.path.exists(image_obj.file.path):
                os.remove(image_obj.file.path)
            image_obj.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
