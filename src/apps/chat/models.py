from django.conf import settings
from django.db import models


class Conversation(models.Model):
    """Uma conversa pertence a um usuário (isolamento por dono).

    Referenciamos o usuário via settings.AUTH_USER_MODEL — nunca importando o User
    diretamente (ver docs/memory/0003). `related_name="conversations"` nos dá
    `user.conversations` do lado do usuário.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="conversations",
    )
    title = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]  # mais recentes primeiro

    def __str__(self) -> str:
        return self.title or f"Conversa {self.pk}"


class Message(models.Model):
    """Uma mensagem dentro de uma conversa (do usuário ou do assistente)."""

    class Role(models.TextChoices):
        USER = "user", "Usuário"
        ASSISTANT = "assistant", "Assistente"

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    role = models.CharField(max_length=16, choices=Role.choices)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]  # ordem cronológica dentro da conversa

    def __str__(self) -> str:
        return f"[{self.role}] {self.content[:40]}"
