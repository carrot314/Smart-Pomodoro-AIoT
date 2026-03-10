import hashlib

from django.db import models

# Create your models here.


class ImageFile(models.Model):
    file = models.ImageField(
        upload_to="images/",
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

    def __str__(self):
        return self.file.url  # 返回名稱

    def save(self, *args, **kwargs):
        if not self.file_hash and self.file:
            hasher = hashlib.sha256()
            for chunk in self.file.chunks():
                hasher.update(chunk)
            self.file_hash = hasher.hexdigest()
            self.file.seek(0)
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "圖片"
        verbose_name_plural = "圖片列表"

        db_table_comment = "圖片"
        ordering = ["id"]
