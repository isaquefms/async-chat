# 0006 — Infra: PostgreSQL + Redis em Docker, com pasta docker/

**Status:** Aceita

## Contexto

Para aprender o **ORM async de verdade** é preciso um driver async real — SQLite faz o Django
cair em thread pool, escondendo o comportamento async. Channels precisa de um channel layer
(Redis). A infra deve ser reprodutível e não poluir a máquina nem a raiz do repositório.

## Decisão

- **PostgreSQL** (via `psycopg` 3, async) como banco, e **Redis** como channel layer/cache.
- Ambos provisionados por **Docker Compose**.
- `docker-compose.yml` fica na **raiz** (para `docker compose up` direto), e os artefatos de
  build ficam em **`docker/`** (`docker/django/Dockerfile` + `entrypoint.sh`,
  `docker/postgres/`, `docker/redis/`).

## Consequências

- Async ORM observável de verdade; Redis pronto para a fase de Channels.
- Onboarding simples: `docker compose up` sobe a infra.
- Pasta `docker/` justifica-se por haver Dockerfile/entrypoint/configs de serviço; se fosse
  só imagens oficiais sem build, um único compose na raiz bastaria.
