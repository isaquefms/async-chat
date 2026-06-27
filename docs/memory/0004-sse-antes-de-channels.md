# 0004 — Streaming: SSE antes de WebSockets/Channels

**Status:** Aceita

## Contexto

A resposta do LLM precisa aparecer token a token, em tempo real. Há dois caminhos: streaming
HTTP (Server-Sent Events) usando recursos **nativos** do Django, ou WebSockets via Django
Channels. Como o foco é aprender, a ordem de introdução importa.

## Decisão

Começar com **SSE** usando `StreamingHttpResponse` + async generator (recurso nativo do core
do Django, sem dependências extras). Só depois evoluir para **WebSockets com Channels + Redis**,
quando o chat precisar ser bidirecional e multiusuário em salas.

## Consequências

- Curva de aprendizado gradual: primeiro async views/generators no core, depois a stack ASGI
  completa do Channels.
- SSE é unidirecional (servidor → cliente); suficiente para a fase inicial, mas será
  substituído por WebSocket nas fases de sala multiusuário.
- Evita trazer Channels/Redis cedo demais, antes dos fundamentos async estarem firmes.
