# 0008 — Salas WebSocket (Channels) separadas do chat SSE privado

**Status:** Aceita

## Contexto

Fases 1–2 entregaram um chat **privado por usuário** (SSE + modelo `Conversation`). A Fase 3
pede chat **multiusuário em tempo real** — vários usuários na mesma sala se vendo ao vivo —,
que é um conceito e um modelo de dados diferentes. Precisávamos introduzir Channels/WebSocket
sem quebrar o que já funcionava.

## Decisão

- Adicionar uma área de **Salas** (`/rooms/`) como recurso **separado**, em vez de reescrever
  o chat privado. Novos models: `Room` (compartilhada) e `RoomMessage` (com `sender` e flag
  `is_bot`). O chat SSE privado (home) permanece intacto.
- WebSocket via **Django Channels**, com **channel layer no Redis** (`channels_redis`).
  `asgi.py` vira um `ProtocolTypeRouter`: HTTP → Django; WebSocket → `AuthMiddlewareStack`
  (resolve `scope["user"]` pela sessão) + `URLRouter` → `ChatRoomConsumer`.
- Cada sala é um **grupo** no channel layer; `group_send` faz o broadcast para todos os
  consumers inscritos. É o que dá o tempo real entre usuários.
- Nesta fase, a resposta do bot é transmitida **inline** dentro de `receive_json`
  (`_bot_reply`), com `group_send` por token.

## Consequências

- Dois recursos async demonstráveis lado a lado: SSE (privado) e WebSocket (salas).
- **Limitação conhecida (proposital):** um consumer processa mensagens serialmente. Enquanto
  `_bot_reply` roda inline (~segundos), o consumer do **remetente** não despacha as mensagens
  de grupo que chegam — elas ficam na fila e são entregues em *burst* ao final. Outros
  usuários (consumers ociosos) recebem em tempo real normalmente. Verificado E2E: observador
  recebe tokens espalhados por ~2,4s; remetente recebe todos de uma vez no fim.
- Essa limitação é exatamente a motivação da **Fase 4** (concorrência): mover `_bot_reply`
  para uma task de background (`asyncio.create_task`) para o `receive_json` retornar na hora.
- `daphne` não é necessário: rodamos sob `uvicorn`, que já serve WebSocket.
