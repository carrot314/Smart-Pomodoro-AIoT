"""
WSGI config for smart_pomodoro project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os

import django_stubs_ext
from django.core.wsgi import get_wsgi_application

django_stubs_ext.monkeypatch()

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "smart_pomodoro.settings")

application = get_wsgi_application()
