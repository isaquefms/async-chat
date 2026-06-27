from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User

# Reaproveita o admin pronto do Django para usuários, agora sobre o nosso modelo.
admin.site.register(User, UserAdmin)
