from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
async def home(request):
    """Home do chat — a primeira *async view* do projeto.

    Conceito em jogo: ao declarar `async def`, o Django executa esta view dentro do event
    loop (sob ASGI), em vez de numa thread síncrona. Aqui ainda não fazemos I/O async de
    verdade — `render` é rápido e síncrono — mas já estamos no "mundo async": é esta a base
    sobre a qual, na Fase 1, vamos transmitir tokens do LLM via StreamingHttpResponse.

    `@login_required` funciona com views async; usuários não autenticados vão para LOGIN_URL.

    Pegadinha #1 do async (e lição desta fase): `request.user` é um objeto *lazy*. Avaliá-lo
    — inclusive dentro do template, via context processor de auth — dispara uma query no ORM.
    O ORM síncrono NÃO pode rodar dentro do event loop, então isso levantaria
    `SynchronousOnlyOperation`. A solução idiomática é resolver o usuário de forma assíncrona
    com `await request.auser()` antes de renderizar; ao reatribuir a `request.user`, o objeto
    deixa de ser lazy e o template não toca mais o banco.
    """
    request.user = await request.auser()
    return render(request, "chat/home.html")
