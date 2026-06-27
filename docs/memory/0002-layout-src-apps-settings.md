# 0002 — Layout do projeto: src layout + apps/ namespaced + settings por ambiente

**Status:** Aceita

## Contexto

Mesmo sendo um projeto de aprendizado, o dono quer praticar a **arquitetura recomendada e
escalável** do Django, não o layout default de `startproject` (tudo na raiz). Precisa ser
fácil de entender, isolar domínio de configuração e suportar múltiplos ambientes.

## Decisão

- **Src layout:** todo o código Python vive em `src/`; a raiz do repo guarda só configs,
  Docker, docs e metadados. `manage.py`/`uvicorn`/testes rodam a partir de `src/`.
- **Config separada dos apps:** `src/config/` contém `asgi.py`, `urls.py` e `settings/`
  dividido em `base.py`, `local.py`, `production.py`.
- **Apps de domínio em `apps/`:** pacote `src/apps/` agrupa `accounts`, `chat`, `llm`.
  Cada `AppConfig.name` é namespaced (`"apps.chat"`), e `INSTALLED_APPS` referencia por
  esse caminho.

## Consequências

- Raiz do repositório limpa; fronteira clara entre configuração e domínio.
- Imports e `INSTALLED_APPS` usam o prefixo `apps.` — é preciso manter `AppConfig.name`
  consistente, senão migrations/labels quebram.
- Settings por ambiente exigem definir `DJANGO_SETTINGS_MODULE` (dev: `config.settings.local`).
