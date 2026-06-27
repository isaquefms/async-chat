"""Ponto de entrada WSGI — mantido por compatibilidade (deploys síncronos clássicos).

O foco do projeto é o ASGI (ver config/asgi.py), mas o Django gera ambos por padrão.
"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

application = get_wsgi_application()
