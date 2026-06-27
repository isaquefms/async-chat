from django.contrib.auth import login
from django.shortcuts import redirect, render

from .forms import SignupForm


def signup(request):
    """Registro de novo usuário.

    View síncrona de propósito: o fluxo de formulário/registro é I/O simples e não é o
    foco async do projeto. O streaming async aparece na view de chat (Fase 1). Mantemos
    aqui o caminho clássico e legível.
    """
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # já loga o usuário recém-criado
            return redirect("chat:home")
    else:
        form = SignupForm()
    return render(request, "registration/signup.html", {"form": form})
