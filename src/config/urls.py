"""Roteamento raiz do projeto."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # Autenticação: usa as views prontas do Django (login/logout) + registro próprio.
    path("accounts/", include("apps.accounts.urls")),
    path("accounts/", include("django.contrib.auth.urls")),
    # App principal.
    path("", include("apps.chat.urls")),
]
