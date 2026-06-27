"""Settings de produção (esqueleto mínimo; endurecer conforme o deploy real)."""
from .base import *  # noqa: F401,F403

DEBUG = False

# Endurecimento básico de segurança. Revisar ao definir o ambiente de deploy.
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 60 * 60 * 24 * 7
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
