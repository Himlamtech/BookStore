"""ASGI config for api_gateway_service project."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "api_gateway_service.settings")

application = get_asgi_application()
