"""Ponto de entrada ASGI — é por aqui que o projeto "fala async".

ASGI (Asynchronous Server Gateway Interface) é o sucessor do WSGI. Enquanto o WSGI
expõe uma função síncrona (uma request por thread, bloqueante), o ASGI expõe um
*callable assíncrono* capaz de lidar com muitas conexões concorrentes num único event
loop — e suporta protocolos de longa duração (SSE, WebSocket) que o WSGI não atende.

`get_asgi_application()` devolve esse callable a partir do projeto Django. O servidor
(uvicorn) importa este `application` e o dirige. Nas próximas fases, este arquivo será
expandido para rotear também WebSocket (Channels) além do HTTP.
"""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

application = get_asgi_application()
