# AGENTS.md

Guia canônico para humanos e agentes de IA que trabalham neste repositório.
(`CLAUDE.md` apenas aponta para cá — mantenha este arquivo como fonte única de verdade.)

## O que é este projeto

`async-chat` é um **chat ao vivo com LLM construído como um projeto de aprendizado**.
O objetivo não é o produto final: é **dominar os recursos assíncronos modernos do Django**
(ASGI, async views, async ORM, streaming/SSE, Django Channels) construindo o sistema em
**fases incrementais**, cada uma introduzindo um conceito async novo sobre uma base que já funciona.

- Plano completo e fases: [docs/plano.md](docs/plano.md)
- Histórico de decisões (por que o projeto é como é): [docs/memory/](docs/memory/)

## Arquitetura (resumo)

Layout escalável: código sob `src/` (**src layout**), apps de domínio agrupados em `apps/`
com nomes namespaced, settings divididos por ambiente, infra em containers.

```
async-chat/
├── docker-compose.yml      # orquestra postgres + redis (+ app)
├── docker/                 # Dockerfile, entrypoint e configs de serviço
├── docs/                   # plano.md + memory/ (decisões)
└── src/
    ├── config/             # settings/{base,local,production}, asgi, urls
    └── apps/               # accounts (custom user), chat, llm (provider trocável)
```

Detalhes e justificativas em [docs/memory/](docs/memory/).

## Stack

- **Django 6.x sob ASGI** (servidor `uvicorn`; `daphne` na fase de Channels)
- **PostgreSQL** via `psycopg` 3 (async ORM real)
- **Redis** (channel layer do Channels + cache)
- **PostgreSQL + Redis via Docker Compose**
- Frontend mínimo: **templates Django + HTMX/JS vanilla**
- Testes: `pytest` + `pytest-asyncio` (ou `AsyncClient` nativo)

## Como rodar (dev)

Caminho fácil — um único comando sobe infra, aplica migrações e inicia o servidor ASGI:

```bash
./run.sh                    # http://127.0.0.1:8000  (Ctrl+C para parar o servidor)
docker compose down         # derruba a infra (Postgres + Redis) quando terminar
```

Passo a passo manual (o que o script faz por baixo). O código vive em `src/` — rode a
partir de `src/` (o Python coloca `src/` no sys.path ao executar `manage.py`):

```bash
docker compose up -d                      # sobe postgres + redis
uv sync                                   # instala/atualiza dependências
uv run python src/manage.py migrate
cd src && uv run uvicorn config.asgi:application --reload
```

Settings: `DJANGO_SETTINGS_MODULE=config.settings.local` em dev (default do manage.py).

## Histórico de implementação

Registro didático do que cada fase entregou, os arquivos-chave e o conceito async
exercitado. O checklist de progresso fica em [docs/plano.md](docs/plano.md).

### Fase 0 — Infra, layout escalável e multiusuário ✅
- **O quê:** projeto Django sob ASGI, layout `src/` + apps namespaced, settings por
  ambiente, custom user model e autenticação (registro/login/logout).
- **Arquivos:** `src/config/*` (`asgi.py`, `settings/`, `urls.py`), `src/apps/accounts/*`
  (`models.User`, `forms`, `views.signup`, `urls`, `admin`), `src/apps/chat/views.home`,
  templates em `src/templates/` + `apps/chat/templates/chat/home.html`.
- **Conceito async:** WSGI × ASGI e a 1ª `async def` view. **Pegadinha vivida:**
  `request.user` é *lazy* e, avaliado em contexto async (inclusive no template), dispara
  ORM síncrono → `SynchronousOnlyOperation`. Correção: `request.user = await request.auser()`
  (ver [docs/memory/0007](docs/memory/0007-resolver-usuario-async-em-views-async.md)).
- **Verificação:** `check` + `migrate` ok; registro/login/logout e home protegida (E2E).

### Fase 1 — Streaming do LLM via SSE (mock) ✅
- **O quê:** provider de LLM mockado atrás de uma interface trocável, transmitindo a
  resposta token a token via Server-Sent Events.
- **Arquivos:** `src/apps/llm/base.py` (protocolo `LLMProvider`), `src/apps/llm/mock.py`
  (`MockLLM` com `asyncio.sleep`), `src/apps/chat/views.py:stream`
  (`StreamingHttpResponse` + async generator), `home.html` (cliente `EventSource`).
- **Conceito async:** async generators + `StreamingHttpResponse`; entre tokens o event loop
  fica livre (`await asyncio.sleep`). **Verificação:** tokens chegando a ~60ms de intervalo.

### Fase 2 — Persistência por usuário com ORM async ✅
- **O quê:** conversas e mensagens por usuário, persistidas no Postgres; histórico e lista
  de conversas na home; resposta do assistente gravada ao fim do streaming.
- **Arquivos:** `src/apps/chat/models.py` (`Conversation`, `Message`),
  `src/apps/chat/admin.py`, `views.py` (`home` lê histórico; `stream` grava mensagens),
  `home.html` (sidebar de conversas + histórico).
- **Conceito async:** ORM assíncrono — `async for` (async comprehension), `afirst`,
  `acreate` (escrita async real via psycopg 3). Isolamento por dono = `filter(user=user)`.
- **Verificação E2E:** conversa criada e recarregada do banco; usuário B não vê dados de A.

### Fase 3 — WebSockets multiusuário com Channels + Redis ✅
- **O quê:** área de **Salas** (`/rooms/`) com chat compartilhado em tempo real via
  WebSocket, ao lado do chat SSE privado (que segue intacto). Ver
  [docs/memory/0008](docs/memory/0008-salas-websocket-separadas-do-chat-sse.md).
- **Arquivos:** `config/asgi.py` (ProtocolTypeRouter + AuthMiddlewareStack + URLRouter),
  `apps/chat/consumers.py` (`ChatRoomConsumer`), `apps/chat/routing.py`,
  `apps/chat/models.py` (`Room`, `RoomMessage`), views `rooms_index`/`room_detail`,
  templates `rooms_index.html` + `room.html` (cliente WebSocket), `CHANNEL_LAYERS` no settings.
- **Conceito async:** consumers async (connect/receive/disconnect), **grupos** no channel
  layer (Redis) e `group_send` para broadcast; `scope["user"]` via AuthMiddlewareStack.
- **Verificação E2E:** 2 usuários na mesma sala; o observador recebe os tokens do bot ao
  vivo (~2,4s de span). **Limitação:** o `_bot_reply` inline bloqueia o consumer do
  remetente, que recebe tudo em *burst* no fim — motivação direta da Fase 4.

## Comandos executados (registro didático)

Referência reproduzível de tudo que foi rodado. Comandos de app assumem `uv` no PATH
(`export PATH="$HOME/.local/bin:$PATH"`), pois o instalador do uv o coloca em `~/.local/bin`.

### Setup do ambiente (uma vez, fora do repo)

```bash
# uv (gerenciador de pacotes/Python) — instalador oficial, sem sudo
curl -LsSf https://astral.sh/uv/install.sh | sh

# Python 3.13 pré-compilado, gerenciado pelo uv
uv python install 3.13

# Plugin `docker compose` v2 (a máquina não tinha) — binário em ~/.docker/cli-plugins, sem sudo
mkdir -p ~/.docker/cli-plugins
curl -sSL "https://github.com/docker/compose/releases/latest/download/docker-compose-linux-$(uname -m)" \
  -o ~/.docker/cli-plugins/docker-compose
chmod +x ~/.docker/cli-plugins/docker-compose
```

> **Gotcha:** tentamos `pyenv install 3.13.14` primeiro, mas falhou com
> `no acceptable C compiler found` — a máquina (Void Linux) não tem toolchain C e o pyenv
> compila do zero. O `uv python install` baixa um CPython pré-compilado e contorna isso
> sem `sudo` nem compilador.

### Ciclo de desenvolvimento

```bash
uv sync                                            # cria .venv e instala deps do pyproject
docker compose up -d                               # sobe Postgres + Redis
uv run python src/manage.py makemigrations         # gera migrações a partir dos models
uv run python src/manage.py migrate                # aplica no Postgres
uv run python src/manage.py check                  # checagem estática do projeto
uv run python src/manage.py shell -c "<código>"    # inspeção pontual (ex.: contagens)
cd src && uv run uvicorn config.asgi:application --reload   # servidor ASGI (ou ./run.sh)
```

### Git

```bash
git add -A
git commit -m "<mensagem>"      # convenção do repo: 'feat: etapa N' / 'feat: fases X-Y ...'
```

## Convenções

- **Apps namespaced:** `AppConfig.name = "apps.<app>"`; `INSTALLED_APPS` usa `"apps.<app>"`.
- **Custom user model** (`apps.accounts.User`) é a fonte de usuário — nunca importar
  `django.contrib.auth.models.User` diretamente; use `get_user_model()` / `settings.AUTH_USER_MODEL`.
- **Provider de LLM** é trocável: implemente o protocolo em `apps/llm/base.py`
  (`async def stream(prompt) -> AsyncIterator[str]`). Views/consumers não dependem da implementação.
- **Async-first:** prefira `async def` views, métodos async do ORM (`aget`, `acreate`,
  `async for`) e `sync_to_async` apenas quando necessário.
- **Decisões importantes viram um registro em `docs/memory/`** (ver o README de lá).

## Princípios de trabalho (para agentes de IA)

Baseado nas *Karpathy guidelines*. Valem para qualquer mudança neste repo:

1. **Think Before Coding** — não assuma. Declare suposições; se há múltiplas interpretações,
   apresente-as em vez de escolher em silêncio; se algo está confuso, pare e pergunte.
2. **Simplicity First** — o mínimo de código que resolve o problema. Sem features além do
   pedido, sem abstrações para código de uso único, sem "flexibilidade" não solicitada.
3. **Surgical Changes** — toque só no necessário. Não "melhore" código adjacente nem
   refatore o que não está quebrado; respeite o estilo existente. Código morto não
   relacionado: comente, não apague.
4. **Goal-Driven Execution** — defina critérios de sucesso verificáveis e itere até passarem.
   Cada fase tem um marco funcional + uma verificação (ver `docs/plano.md`).

Como este é um projeto de **aprendizado**: ao implementar, explique o conceito async que
está sendo exercitado e por quê — o entendimento importa tanto quanto o código funcionar.
