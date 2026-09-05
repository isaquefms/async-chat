# Plano — Chat ao vivo com LLM para aprender Django Async

## Context

O objetivo **não é o produto, é o aprendizado**. O usuário quer dominar os recursos
assíncronos modernos do Django (ASGI, async views, async ORM, streaming, Channels)
construindo, em fases incrementais, um chat ao vivo com um LLM. Cada fase introduz
um conceito async novo sobre uma base que já funciona, evitando despejar tudo de uma vez.

Decisões já fechadas com o usuário:
- **LLM mockado** no início (streaming falso), atrás de uma interface trocável; depois
  vira modelo local (ex: Ollama) ou API. Fica num **app próprio** (`apps/llm`).
- **SSE primeiro** (recurso nativo do Django), **Channels/WebSockets depois**.
- **PostgreSQL + Redis** provisionados via **Docker Compose**.
- **Frontend mínimo**: templates Django + HTMX/JS vanilla, para manter o foco no backend.
- **Multiusuário desde o início**: autenticação + conversas por usuário.
- **Arquitetura escalável recomendada**: apps isolados dentro de `apps/`, settings
  divididos por ambiente, **custom user model** desde a primeira migração.

## Stack

- Django 5.x rodando sob **ASGI** (servidor: `uvicorn`, com `daphne` na fase de Channels).
- **PostgreSQL** via `psycopg` 3 (suporte async real para o ORM).
- **Redis** (channel layer do Channels + cache).
- `python-dotenv`/`django-environ` para config; `docker compose` para Postgres + Redis.
- Testes: `pytest` + `pytest-asyncio` (ou o `AsyncClient` nativo do Django).

## Arquitetura e estrutura do projeto

Layout escalável recomendado para Django: **config do projeto separado dos apps de
domínio**, todos os apps de domínio agrupados sob o pacote `apps/`, e **settings
divididos por ambiente**. Cada app é autocontido (models, views, urls, templates próprios).

Todo o código Python fica sob `src/` (**src layout**), separado da raiz do repositório,
que guarda só configs, Docker e metadados.

```
async-chat/
├── docker-compose.yml          # orquestra os serviços (fica na raiz p/ `docker compose up` direto)
├── docker/                     # artefatos de build dos containers
│   ├── django/
│   │   ├── Dockerfile          # imagem da app Django (ASGI)
│   │   └── entrypoint.sh       # espera o Postgres, roda migrations, sobe uvicorn
│   ├── postgres/
│   │   └── init.sql            # init/extensões do banco (se preciso)
│   └── redis/
│       └── redis.conf          # config do Redis (se preciso)
├── docs/
│   └── plano.md                # este documento
├── .env / .env.example
├── pyproject.toml              # deps (uv)
├── README.md
└── src/                        # raiz do código Python (src layout)
    ├── manage.py
    ├── config/                 # config do projeto (não é app de domínio)
    │   ├── settings/
    │   │   ├── base.py          # comum
    │   │   ├── local.py         # dev
    │   │   └── production.py
    │   ├── asgi.py              # ponto central do aprendizado ASGI
    │   ├── urls.py
    │   └── wsgi.py
    └── apps/                    # apps de domínio (pacote Python)
        ├── __init__.py
        ├── accounts/            # multiusuário: custom user model + auth
        │   ├── models.py        # User(AbstractUser) — desde a 1ª migração
        │   ├── views.py         # login/registro
        │   └── apps.py          # name = "apps.accounts"
        ├── chat/                # app principal do chat
        │   ├── models.py        # Conversation, Message (FK -> User)
        │   ├── views.py         # async views + SSE
        │   ├── consumers.py     # (fase 3) Channels
        │   ├── templates/chat/
        │   └── apps.py          # name = "apps.chat"
        └── llm/                 # provider de LLM, isolado e trocável
            ├── base.py          # protocolo: async def stream(prompt) -> AsyncIterator[str]
            ├── mock.py          # gerador async que emite tokens com asyncio.sleep
            └── apps.py          # name = "apps.llm"
```

Notas de arquitetura:
- **Pasta `docker/`:** `docker-compose.yml` na raiz referencia os artefatos em `docker/`
  (Dockerfile da app, entrypoint, configs de serviço). Separa o build da app da raiz do repo
  e deixa claro o que cada serviço precisa.
- **Src layout:** `src/` é a raiz do código; `manage.py`, `uvicorn` e os testes rodam a
  partir de `src/` (ou com `src` no `PYTHONPATH`). Mantém a raiz do repo limpa.
- Cada `AppConfig.name` usa o caminho com namespace (`"apps.chat"`, etc.); `INSTALLED_APPS`
  referencia os apps por esse caminho.
- **Custom user model (`apps.accounts.User`) criado já na Fase 0**, antes da primeira
  migração — trocar depois é doloroso. `AUTH_USER_MODEL = "accounts.User"`.
- A peça reaproveitada por todas as fases é a **interface de LLM** (`apps/llm/base.py`):
  um `async def stream(prompt) -> AsyncIterator[str]`. Mock e, depois, modelo real
  implementam o mesmo contrato — nenhuma view/consumer muda ao trocar.

## Fases (cada uma é um marco funcional + um conceito async)

### Fase 0 — Infra, layout escalável e multiusuário
- `docker-compose.yml` com Postgres e Redis; `.env`; settings divididos (`config/settings/`).
- Pacote `apps/` com `accounts`, `chat`, `llm` registrados via `AppConfig` namespaced.
- **Custom user model** (`apps.accounts.User`) e `AUTH_USER_MODEL` antes da 1ª migração.
- Auth básica: registro, login, logout (views de auth do Django) com templates mínimos.
- Projeto rodando via `uvicorn config.asgi:application`; home (async view) protegida por login.
- **Aprende:** WSGI vs ASGI, papel do `asgi.py`/servidor ASGI, event loop sob `async def`;
  e a base de projeto escalável (apps namespaced, settings por ambiente, custom user).

### Fase 1 — Streaming do LLM via SSE (mock)
- `apps/llm/mock.py`: gerador async que "digita" a resposta token a token com `asyncio.sleep`.
- Async view (login-required) retornando `StreamingHttpResponse` de um async generator (SSE).
- Front: form de mensagem + `EventSource`/HTMX consumindo o stream e renderizando token a token.
- **Aprende:** `async def` views, async generators, `StreamingHttpResponse` async,
  `asyncio.sleep`, noções de `sync_to_async`, autenticação em view async.

### Fase 2 — Persistência por usuário com ORM async
- Models `Conversation` e `Message`, com `Conversation` ligada ao `User` (FK).
- Cada usuário vê só suas conversas; salvar/ler com a API async do ORM:
  `acreate`, `aget`, `async for`, `aget_or_create`.
- **Aprende:** métodos async do ORM, o que ainda exige `sync_to_async`, limitações
  (lazy queries, acesso a relações/`request.auser()`), transações em contexto async.

### Fase 3 — WebSockets multiusuário com Channels + Redis
- Adiciona Channels; channel layer no Redis; `ProtocolTypeRouter` + `AuthMiddlewareStack`
  (usuário autenticado disponível no `scope` do WebSocket).
- `AsyncWebsocketConsumer` para chat bidirecional; salas/grupos com vários usuários reais.
- Migra o streaming do LLM de SSE para WebSocket.
- **Aprende:** consumers async, channel layers, groups, routing, auth no scope WebSocket,
  a stack ASGI completa.

### Fase 4 — Concorrência e trabalho em background
- `asyncio.gather`/`create_task` para tarefas concorrentes (ex: broadcast + persistência).
- Cancelamento/timeouts de streams; async middleware.
- **Aprende:** orquestrar tasks async, cancelamento, timeouts, middleware async.

### Fase 5 — Testes async e LLM real
- Testes com `AsyncClient` e testes de consumers (Channels `WebsocketCommunicator`).
- Troca o mock pelo provider real (modelo local/API) implementando a mesma interface.
- **Aprende:** testar views/consumers async; isolar I/O externo atrás da interface.

## Memória (salvar após aprovação)

Criar em `memory/` (do Claude):
- `project-async-chat.md` (type: project) — objetivo de aprendizado, decisões de stack,
  fase atual, link para este plano.
- Atualizar `MEMORY.md` com um ponteiro de uma linha.

Atualizar a **fase atual** ao fim de cada fase, para retomar mesmo perdendo a sessão.

## Verificação (por fase)

- Fase 0: `docker compose up` sobe Postgres+Redis; `manage.py check` + migração ok;
  registro/login funcionam; home async exige login; `uvicorn config.asgi:application` serve.
- Fase 1: usuário logado digita mensagem e vê a resposta aparecendo token a token.
- Fase 2: conversas são por usuário; recarregar mostra o histórico do Postgres; um usuário
  não vê conversas de outro.
- Fase 3: dois usuários logados na mesma sala recebem mensagens em tempo real via WebSocket.
- Fase 4/5: tasks concorrentes sem race; suíte de testes async passando (`pytest`).

## Escopo da primeira execução

Implementar **Fase 0 + Fase 1** e salvar a memória do projeto. As fases seguintes ficam
documentadas aqui e na memória para continuarmos uma a uma.

## Status

- [x] Fase 0 — Infra, layout escalável e multiusuário ✅ (Postgres+Redis em Docker, uv+Python 3.13,
      src layout, apps namespaced, custom user, auth, home async verificada E2E)
- [x] Fase 1 — Streaming do LLM via SSE (mock) ✅ (provider mock atrás de protocolo,
      StreamingHttpResponse + async generator, SSE consumido por EventSource; tokens
      verificados chegando a ~60ms de intervalo)
- [x] Fase 2 — Persistência por usuário com ORM async ✅ (models Conversation/Message,
      ORM async `acreate`/`afirst`/`async for`, histórico e lista de conversas, persistência
      da resposta ao fim do streaming; persistência e isolamento por usuário verificados E2E)
- [x] Fase 3 — WebSockets multiusuário com Channels + Redis ✅ (Channels + channel layer
      Redis, asgi ProtocolTypeRouter + AuthMiddlewareStack, ChatRoomConsumer com grupos,
      salas compartilhadas Room/RoomMessage; broadcast em tempo real verificado E2E com 2
      usuários. Limitação conhecida: `_bot_reply` inline bloqueia o consumer do remetente →
      Fase 4)
- [ ] Fase 4 — Concorrência e trabalho em background
- [ ] Fase 5 — Testes async e LLM real
