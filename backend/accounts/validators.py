import re

from django.core import validators
from django.utils.deconstruct import deconstructible
from django.utils.translation import gettext_lazy as _


@deconstructible
class ASCIIUserIDValidator(validators.RegexValidator):
    regex = r"^[a-zA-Z0-9]+\Z"
    message = _(
        "僅支持使用數字以及大小寫字母"
    )
    flags = re.ASCII