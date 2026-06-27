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

- **Django 5.x sob ASGI** (servidor `uvicorn`; `daphne` na fase de Channels)
- **PostgreSQL** via `psycopg` 3 (async ORM real)
- **Redis** (channel layer do Channels + cache)
- **PostgreSQL + Redis via Docker Compose**
- Frontend mínimo: **templates Django + HTMX/JS vanilla**
- Testes: `pytest` + `pytest-asyncio` (ou `AsyncClient` nativo)

## Como rodar (dev)

> O código vive em `src/` — rode comandos a partir de `src/` (ou com `src` no `PYTHONPATH`).

```bash
docker compose up -d                      # sobe postgres + redis
cd src
uv run python manage.py migrate
uv run python manage.py runserver         # ou: uvicorn config.asgi:application --reload
```

Settings: `DJANGO_SETTINGS_MODULE=config.settings.local` em dev.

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
