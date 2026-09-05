import json

from django.contrib.auth.decorators import login_required
from django.http import Http404, StreamingHttpResponse
from django.shortcuts import redirect, render
from django.utils.text import slugify

from apps.llm.mock import MockLLM

from .models import Conversation, Message, Room, RoomMessage


@login_required
async def home(request):
    """Home do chat — lista as conversas do usuário e o histórico da conversa atual.

    Aqui o ORM async aparece na leitura. Note os dois padrões:

    - `[c async for c in qs]` — *async comprehension*. `async for` itera um queryset de
      forma assíncrona: cada lote de linhas é buscado no banco sem bloquear o event loop.
      (Um `list(qs)` ou `for x in qs` síncrono levantaria SynchronousOnlyOperation.)
    - `await qs.afirst()` — versão async de `.first()`. O ORM oferece um par `a*` para os
      métodos que tocam o banco: `aget`, `acreate`, `afirst`, `aget_or_create`, `acount`...

    O isolamento por usuário é só um `filter(user=user)`: cada um enxerga apenas o que é seu.
    """
    user = await request.auser()
    request.user = user

    conversations = [c async for c in Conversation.objects.filter(user=user)]

    current = None
    c_id = request.GET.get("c")
    if c_id and c_id.isdigit():
        current = await Conversation.objects.filter(user=user, pk=c_id).afirst()

    history = []
    if current is not None:
        history = [m async for m in current.messages.all()]

    return render(
        request,
        "chat/home.html",
        {"conversations": conversations, "current": current, "history": history},
    )


@login_required
async def stream(request):
    """Transmite a resposta do LLM (SSE) e persiste a conversa com o ORM async.

    Novidade da Fase 2: agora escrevemos no banco de dentro de um contexto async, com
    `await Model.objects.acreate(...)`. Como usamos psycopg 3 async, essa escrita é I/O
    assíncrono de verdade — não bloqueia o event loop. Repare que persistimos a resposta
    do assistente *ao final* do streaming: acumulamos os tokens e gravamos o texto completo.
    """
    user = await request.auser()
    request.user = user

    prompt = request.GET.get("prompt", "").strip()
    c_id = request.GET.get("c")

    # Recupera a conversa (se for do usuário) ou cria uma nova na primeira mensagem.
    conversation = None
    if c_id and c_id.isdigit():
        conversation = await Conversation.objects.filter(user=user, pk=c_id).afirst()
    if conversation is None:
        conversation = await Conversation.objects.acreate(
            user=user, title=prompt[:120] or "Nova conversa"
        )

    # Persiste a mensagem do usuário (escrita async no banco).
    await Message.objects.acreate(
        conversation=conversation, role=Message.Role.USER, content=prompt
    )

    provider = MockLLM()

    async def event_stream():
        # Primeiro, informa ao cliente o id da conversa (útil quando ela acabou de nascer).
        yield f"event: meta\ndata: {json.dumps({'conversation_id': conversation.pk})}\n\n"

        chunks: list[str] = []
        async for token in provider.stream(prompt):
            chunks.append(token)
            yield f"data: {json.dumps({'token': token})}\n\n"

        # Ao terminar o streaming, grava a resposta completa do assistente.
        await Message.objects.acreate(
            conversation=conversation,
            role=Message.Role.ASSISTANT,
            content="".join(chunks),
        )
        yield "event: done\ndata: {}\n\n"

    response = StreamingHttpResponse(event_stream(), content_type="text/event-stream")
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    return response


# --- Fase 3: salas WebSocket ---------------------------------------------------------
# Estas views só servem o HTML e o histórico; a troca de mensagens em tempo real acontece
# no WebSocket (consumers.py). São async só para exercitar o ORM async (afirst, async for).


@login_required
async def rooms_index(request):
    """Lista salas e permite criar/entrar em uma (compartilhadas entre todos os usuários)."""
    user = await request.auser()
    request.user = user

    if request.method == "POST":
        name = (request.POST.get("name") or "").strip()
        if name:
            slug = slugify(name)[:60] or "sala"
            room, _ = await Room.objects.aget_or_create(slug=slug, defaults={"name": name})
            return redirect("chat:room", slug=room.slug)

    rooms = [r async for r in Room.objects.all()]
    return render(request, "chat/rooms_index.html", {"rooms": rooms})


@login_required
async def room_detail(request, slug):
    """Página de uma sala: histórico + cliente WebSocket (ver template)."""
    user = await request.auser()
    request.user = user

    room = await Room.objects.filter(slug=slug).afirst()
    if room is None:
        raise Http404("Sala não encontrada.")

    # select_related("sender") evita query lazy por mensagem ao montar o histórico.
    history = [m async for m in room.messages.select_related("sender").all()]
    return render(request, "chat/room.html", {"room": room, "history": history})
