# 0003 — Multiusuário com custom user model desde o início

**Status:** Aceita

## Contexto

O chat é multiusuário: cada pessoa tem suas próprias conversas e, nas fases de WebSocket,
vários usuários reais interagem em salas. Trocar o modelo de usuário depois que já existem
migrations é uma das operações mais dolorosas do Django.

## Decisão

Criar um **custom user model** (`apps.accounts.User`, herdando de `AbstractUser`) e definir
`AUTH_USER_MODEL = "accounts.User"` **antes da primeira migração**. Autenticação
(registro/login/logout) entra já na Fase 0. `Conversation` tem FK para o usuário.

Código nunca importa `django.contrib.auth.models.User` diretamente — usa `get_user_model()`
ou `settings.AUTH_USER_MODEL`.

## Consequências

- Liberdade para estender o usuário no futuro sem migração traumática.
- Nas views/consumers async, obter o usuário exige cuidado (`request.auser()`,
  `AuthMiddlewareStack` no scope do WebSocket) — isso vira material de aprendizado.
- Pequeno overhead inicial de setup já na Fase 0.
