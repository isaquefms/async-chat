# Memória de decisões (ADRs)

Este diretório registra **por que** o projeto é como é. Cada arquivo é um
*Architecture Decision Record* (ADR): uma decisão, seu contexto e suas consequências.
A intenção é que qualquer pessoa (ou agente de IA) que chegue ao projeto entenda o que
direcionou as escolhas até aqui, sem precisar reconstruir o raciocínio.

## Convenção

- Um arquivo por decisão, nomeado `NNNN-titulo-em-kebab-case.md` (numeração sequencial).
- Estrutura de cada ADR:
  - **Status:** Proposta | Aceita | Substituída por NNNN | Descontinuada
  - **Contexto:** o problema/força que motivou a decisão
  - **Decisão:** o que foi decidido
  - **Consequências:** trade-offs, o que isso facilita e o que custa
- Decisões não se editam para "mudar de ideia": cria-se um ADR novo que substitui o antigo
  (marque o antigo como *Substituída por NNNN*).

## Índice

- [0001 — Projeto orientado a aprendizado de Django async em fases](0001-projeto-orientado-a-aprendizado-em-fases.md)
- [0002 — Layout do projeto: src layout + apps/ namespaced + settings por ambiente](0002-layout-src-apps-settings.md)
- [0003 — Multiusuário com custom user model desde o início](0003-multiusuario-custom-user.md)
- [0004 — Streaming: SSE antes de WebSockets/Channels](0004-sse-antes-de-channels.md)
- [0005 — LLM mockado atrás de uma interface trocável](0005-llm-mockado-interface-trocavel.md)
- [0006 — Infra: PostgreSQL + Redis em Docker, com pasta docker/](0006-infra-postgres-redis-docker.md)
- [0007 — Resolver o usuário com `await request.auser()` em views async](0007-resolver-usuario-async-em-views-async.md)
- [0008 — Salas WebSocket (Channels) separadas do chat SSE privado](0008-salas-websocket-separadas-do-chat-sse.md)
