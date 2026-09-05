"""Consumer WebSocket da sala de chat (Fase 3).

Um *consumer* é o equivalente assíncrono de uma view, mas para conexões de longa duração
(WebSocket) em vez de request/response. `AsyncJsonWebsocketConsumer` já serializa/parseia
JSON para nós (`send_json` / `receive_json`).

Ideia central dos **grupos**: cada sala é um grupo no channel layer (Redis). Quando alguém
manda algo, chamamos `group_send` — e o Redis entrega a mensagem a *todos* os consumers
inscritos naquele grupo, mesmo que estejam em processos diferentes. É isso que faz dois
usuários na mesma sala se verem em tempo real.

Cada mensagem enviada a um grupo tem um `type` (ex.: "chat.message"); o Channels chama
automaticamente o método de mesmo nome com pontos virando underscores (`chat_message`).
"""
import uuid

from channels.generic.websocket import AsyncJsonWebsocketConsumer

from apps.llm.mock import MockLLM

from .models import Room, RoomMessage


class ChatRoomConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        # `scope["user"]` foi populado pelo AuthMiddlewareStack a partir da sessão.
        self.user = self.scope["user"]
        if not self.user.is_authenticated:
            await self.close()
            return

        self.slug = self.scope["url_route"]["kwargs"]["slug"]
        self.room = await Room.objects.filter(slug=self.slug).afirst()
        if self.room is None:
            await self.close()
            return

        self.group_name = f"room_{self.slug}"
        # Inscreve este canal (esta conexão) no grupo da sala.
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        # Avisa a sala que alguém entrou (broadcast para todos).
        await self.channel_layer.group_send(
            self.group_name,
            {"type": "presence", "event": "join", "user": self.user.get_username()},
        )

    async def disconnect(self, code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_send(
                self.group_name,
                {"type": "presence", "event": "leave", "user": self.user.get_username()},
            )
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive_json(self, content, **kwargs):
        text = (content.get("message") or "").strip()
        if not text:
            return

        # 1) Persiste a mensagem do usuário e transmite para TODA a sala.
        await RoomMessage.objects.acreate(room=self.room, sender=self.user, content=text)
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "chat.message",
                "sender": self.user.get_username(),
                "content": text,
                "is_bot": False,
            },
        )

        # 2) Resposta do bot, transmitida token a token para todos (streaming via grupo).
        await self._bot_reply(text)

    async def _bot_reply(self, prompt):
        # Um id agrupa os tokens desta resposta no cliente (uma "bolha" só).
        message_id = uuid.uuid4().hex
        await self.channel_layer.group_send(
            self.group_name,
            {"type": "chat.start", "message_id": message_id, "sender": "bot"},
        )

        chunks: list[str] = []
        async for token in MockLLM().stream(prompt):
            chunks.append(token)
            await self.channel_layer.group_send(
                self.group_name,
                {"type": "chat.token", "message_id": message_id, "token": token},
            )

        await self.channel_layer.group_send(
            self.group_name, {"type": "chat.end", "message_id": message_id}
        )
        # Persiste a resposta completa do bot ao final.
        await RoomMessage.objects.acreate(
            room=self.room, is_bot=True, content="".join(chunks)
        )

    # ----- handlers de grupo (chamados via event["type"]) -----------------------------
    async def chat_message(self, event):
        await self.send_json(
            {
                "kind": "message",
                "sender": event["sender"],
                "content": event["content"],
                "is_bot": event["is_bot"],
            }
        )

    async def chat_start(self, event):
        await self.send_json(
            {"kind": "start", "message_id": event["message_id"], "sender": event["sender"]}
        )

    async def chat_token(self, event):
        await self.send_json(
            {"kind": "token", "message_id": event["message_id"], "token": event["token"]}
        )

    async def chat_end(self, event):
        await self.send_json({"kind": "end", "message_id": event["message_id"]})

    async def presence(self, event):
        await self.send_json(
            {"kind": "presence", "event": event["event"], "user": event["user"]}
        )
