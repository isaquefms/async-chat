from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    # Nome namespaced (o app vive em src/apps/accounts).
    name = "apps.accounts"
    # Label curto usado pelo Django (ex.: AUTH_USER_MODEL = "accounts.User").
    label = "accounts"
