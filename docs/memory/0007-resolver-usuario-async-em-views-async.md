# 0007 — Resolver o usuário com `await request.auser()` em views async

**Status:** Aceita

## Contexto

Na Fase 0, a home (`apps/chat/views.py`) é uma `async def` view. Ao renderizar o template,
o context processor de auth avalia `request.user`, que é um objeto *lazy*. Avaliá-lo dispara
uma query no ORM síncrono — proibida dentro do event loop —, levantando
`SynchronousOnlyOperation: You cannot call this from an async context`.

Esta é uma pegadinha recorrente do Django async: o ORM síncrono não pode ser chamado a
partir do event loop, e acessos *lazy* (user, relações, querysets) escondem essas chamadas.

## Decisão

Em views `async`, **resolver o usuário de forma assíncrona antes de qualquer render/uso**:

```python
request.user = await request.auser()
```

`request.auser()` é a API async do Django para obter o usuário. Reatribuir a `request.user`
troca o objeto lazy pelo usuário já carregado, então o template (e o resto da view) não
tocam mais o banco de forma síncrona.

Regra geral do projeto: dentro de contexto async, todo I/O de banco passa pela API async
(`aget`, `acreate`, `async for`, `request.auser()`); quando não houver versão async, usar
`sync_to_async` explicitamente.

## Consequências

- Views async que renderizam templates com dados do usuário funcionam sob ASGI.
- Cria um hábito explícito: pensar em "isto toca o banco?" antes de usar algo em contexto async.
- Em fases seguintes (ORM async, Channels), a mesma disciplina se aplica.
