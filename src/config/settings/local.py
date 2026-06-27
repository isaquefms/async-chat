"""Settings de desenvolvimento."""
from .base import *  # noqa: F401,F403

# Em dev, e-mails (ex: futuros fluxos de senha) vão para o console.
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Conveniências de dev podem entrar aqui (django-debug-toolbar, etc.) conforme o projeto cresce.
