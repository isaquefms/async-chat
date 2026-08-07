#!/usr/bin/env bash
#
# Script de desenvolvimento: sobe tudo que a app precisa e inicia o servidor ASGI.
#
# Passos:
#   1. Garante que o uv está no PATH.
#   2. Sobe a infra (Postgres + Redis) em containers.
#   3. Espera o Postgres ficar pronto (senão o migrate falha).
#   4. Sincroniza dependências e aplica migrações.
#   5. Inicia o uvicorn (com autoreload) no host.
#
# A infra continua rodando ao encerrar (Ctrl+C só para o servidor).
# Para derrubar a infra:  docker compose down
#
set -euo pipefail
cd "$(dirname "$0")"

# 1) uv (instalado em ~/.local/bin pelo instalador oficial)
export PATH="$HOME/.local/bin:$PATH"

# 2) infra
echo "==> Subindo Postgres + Redis..."
docker compose up -d

# 3) espera o Postgres aceitar conexões
echo "==> Aguardando o Postgres ficar pronto..."
until docker compose exec -T postgres pg_isready -q; do
  sleep 1
done

# 4) deps + migrações
echo "==> Sincronizando dependências (uv sync)..."
uv sync --quiet
echo "==> Aplicando migrações..."
uv run python src/manage.py migrate

# 5) servidor ASGI
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"
echo "==> Servidor em http://$HOST:$PORT  (Ctrl+C para parar)"
cd src
exec uv run uvicorn config.asgi:application --reload --host "$HOST" --port "$PORT"
