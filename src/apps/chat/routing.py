"""Rotas de WebSocket (análogo ao urls.py, mas para o protocolo websocket).

O URLRouter no asgi.py casa o caminho da conexão WebSocket com o consumer.
"""
from django.urls import path

from . import consumers

websocket_urlpatterns = [
    path("ws/room/<slug:slug>/", consumers.ChatRoomConsumer.as_asgi()),
]
