import hashlib

from django.db import models
from django.utils.deconstruct import deconstructible


# 1. 定義一個統一的路徑生成器，加上 @deconstructible 讓 Django 的 migration 能看懂它
@deconstructible
class HashedUploadPath:
    def __init__(self, folder_name):
        # 初始化時，指定這個模型的文件要放在哪個資料夾
        self.folder_name = folder_name

    def __call__(self, instance, filename):
        # 取得副檔名 (例如 .jpg, .png)
        ext = filename.split('.')[-1].lower()
        
        # 確保 instance 有 file_hash 屬性，防呆機制
        if hasattr(instance, 'file_hash') and instance.file_hash:
            short_hash = instance.file_hash[:12]
        else:
            short_hash = "unhashed_file"

        # 回傳組合好的路徑： folder_name/abcdef123456.jpg
        return f"{self.folder_name}/{short_hash}.{ext}"


# 2. 你的 ImageFile 模型
class ImageFile(models.Model):
    file = models.ImageField(
        # ✨ 這裡直接呼叫並傳入資料夾名稱！未來有 VideoFile 就傳入 "videos"
        upload_to=HashedUploadPath("images"), 
        verbose_name="圖片文件",
        help_text="圖片文件",
    )
    file_hash = models.CharField(
        max_length=64,
        unique=True,
        editable=False,
        verbose_name="圖片哈希",
        help_text="圖片哈希",
    )

    class Meta:
        verbose_name = "圖片"
        verbose_name_plural = "圖片列表"
        db_table_comment = "圖片"
        ordering = ["id"]

    def __str__(self):
        return self.file.url

    def save(self, *args, **kwargs):
        if not self.file_hash and self.file:
            hasher = hashlib.sha256()
            for chunk in self.file.chunks():
                hasher.update(chunk)
            self.file_hash = hasher.hexdigest()
            self.file.seek(0)
        super().save(*args, **kwargs)