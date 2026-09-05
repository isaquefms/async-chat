"""Ponto de entrada ASGI — agora fala HTTP *e* WebSocket.

Até a Fase 2, `application` era só o app HTTP do Django. Com o Channels, ele vira um
`ProtocolTypeRouter`: um "porteiro" que olha o tipo de conexão e a encaminha:

- `http`      -> o app HTTP tradicional do Django (views, SSE, etc.)
- `websocket` -> a stack do Channels: `AuthMiddlewareStack` (resolve `scope["user"]` a
                 partir da sessão) envolvendo um `URLRouter` que casa a URL do WebSocket
                 com o consumer certo.

Ordem importa: `get_asgi_application()` precisa ser chamado ANTES de importar qualquer
coisa que toque models/consumers, para o registry de apps do Django já estar carregado.
"""
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

from django.core.asgi import get_asgi_application

# Inicializa o Django (carrega apps/models) antes de importar o routing dos consumers.
django_asgi_app = get_asgi_application()

from channels.auth import AuthMiddlewareStack  # noqa: E402
from channels.routing import ProtocolTypeRouter, URLRouter  # noqa: E402

from apps.chat.routing import websocket_urlpatterns  # noqa: E402

application = ProtocolTypeRouter(
    {
        "http": django_asgi_app,
        "websocket": AuthMiddlewareStack(URLRouter(websocket_urlpatterns)),
    }
)
