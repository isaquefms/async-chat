from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Usuário do sistema.

    Por ora é uma extensão "vazia" de AbstractUser — herda username, email, senha, etc.
    O ganho não é funcional agora, e sim estratégico: ter um modelo próprio desde a 1ª
    migração nos deixa estender o usuário no futuro sem a migração traumática de trocar
    AUTH_USER_MODEL depois (ver docs/memory/0003).
    """

    def __str__(self) -> str:
        return self.get_username()
