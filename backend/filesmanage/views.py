import os
from django.shortcuts import render
from django.shortcuts import get_object_or_404

# Create your views here.

from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from rest_framework import serializers
from drf_spectacular.utils import (
    extend_schema,
    OpenApiResponse,
    OpenApiExample,
    OpenApiParameter,
    inline_serializer,
)
from rest_framework.permissions import AllowAny

from filesmanage.models import ImageFile
from filesmanage.serializers import ImageFileSerializer
from filesmanage.handlers import ImageHandler

from PIL import Image, UnidentifiedImageError
from common.my_extend_schema import (
    get_details_extend_schema,
    create_object_extend_schema,
    get_list_extend_schema,
    updata_object_extend_schema,
    delete_object_extend_schema,
    check_is_acteve_extend_schema,
    delete_list_extend_schema,
)


class ImageFileView(APIView):

    DEFAULT_SIZES = {
        "USER_PROFILE": (400, 400),
        "BLOG_HERO": (1920, 1080),
    }

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return super().get_permissions()

    @get_list_extend_schema(view_obj="圖片", response_serializer=ImageFileSerializer)
    def get(self, request):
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
                "purpose": serializers.CharField(help_text="上傳圖片的用途")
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
    def post(self, request):
        images = self.request.FILES.getlist("files")
        purpose = str(self.request.data.get("purpose")).upper()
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
                    img.save(image.name)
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

    @delete_list_extend_schema(
        view_obj="圖片",
        request_serializer=inline_serializer(
            name="刪除多張圖片",
            fields={
                "images_urls": serializers.ListField(
                    child=serializers.IntegerField(), help_text="要刪除的圖片的id列表"
                ),
                "errors": serializers.ListField(
                    child=serializers.CharField(),
                    required=False,
                    help_text="失敗時的錯誤信息",
                ),
            },
        ),
    )
    def delete(self, request):
        images_id = self.request.data["delete_images_id"]
        for image in images_id:
            image_boj = get_object_or_404(ImageFile, pk=image)
            os.remove(image_boj.file.path)
            image_boj.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
