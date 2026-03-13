import hashlib
from abc import ABC, abstractmethod

from PIL import Image, UnidentifiedImageError

from filesmanage.models import ImageFile


class BaseFileHandler(ABC):
    """文件处理基类，定义通用接口"""

    model = None  # 子类需要指定具体的模型类

    @abstractmethod
    def validate_file(self, file):
        """子类实现具体的验证逻辑"""
        pass

    @staticmethod
    def _calculate_hash(file, algo="sha256"):
        """计算文件哈希，静态方法，不依赖实例"""
        hasher = getattr(hashlib, algo)()
        for chunk in file.chunks():
            hasher.update(chunk)
        return hasher.hexdigest()


class ImageHandler(BaseFileHandler):
    """图片处理器，负责处理图片上传与去重"""

    model = ImageFile

    DEFAULT_FORMATS = ["PNG", "APNG", "GIF", "JPEG", "WEBP"]
    DEFAULT_SIZE = (400, 400)  # width, height

    def getObj(self, pk):
        obj = self.model.objects.get(pk=pk)
        return obj

    def only_save_once(self, file):
        """只保存一次，去重处理"""
        file_hash = self._calculate_hash(file, "sha256")
        image_obj, created = self.model.objects.get_or_create(
            file_hash=file_hash,
            defaults={"file": file},
        )
        return image_obj.pk, image_obj.file.url, created

    def validate_file(self, file, allow_formats=None, allow_size=None):
        """验证文件，如果不合法则抛出 ValueError"""
        if allow_formats is None:
            allow_formats = self.DEFAULT_FORMATS
        if allow_size is None:
            allow_size = self.DEFAULT_SIZE

        try:
            img = Image.open(file)
        except UnidentifiedImageError:
            raise ValueError(f"e1 無法打開文件{file.name}，請確認是否為圖片文件")

        if img.format.upper() not in allow_formats:
            raise ValueError(f"e2 {file.name}不支援的圖片格式: {img.format}")
        width, height = img.size
        max_width, max_height = allow_size
        if width > max_width or height > max_height:
            raise ValueError(
                f"e3 圖片{file.name}尺寸過大: {width}x{height}, 已縮放為最大允許 {max_width}x{max_height}"
            )

    def is_valid_file(self, file, allow_formats=None, allow_size=None):
        """快速布尔检查文件是否合法"""
        try:
            self.validate_file(file, allow_formats, allow_size)
            return True
        except ValueError:
            return False
