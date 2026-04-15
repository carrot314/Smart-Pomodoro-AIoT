from rest_framework import serializers

from filesmanage.models import ImageFile


class ImageFileSerializer(serializers.ModelSerializer):
    file = serializers.FileField(use_url=True)

    class Meta:
        model = ImageFile
        fields = ["id", "file"]
