from django.urls import path

from . import views

# As views de login/logout vêm de django.contrib.auth.urls (incluídas em config/urls.py).
# Aqui adicionamos só o que é nosso: o registro.
urlpatterns = [
    path("signup/", views.signup, name="signup"),
]
