from django.contrib.auth.forms import UserCreationForm

from .models import User


class SignupForm(UserCreationForm):
    """Formulário de registro ligado ao nosso User customizado.

    UserCreationForm já cuida de senha + confirmação e validações; só apontamos o Meta
    para o nosso modelo em vez do User padrão do Django.
    """

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)
