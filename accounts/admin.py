from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Utilisateur

from accounts.models import Membre
from accounts.models import Role

# Register your models here.
admin.site.register(Membre)
admin.site.register(Role)

@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    list_display = (
        "username",
        "first_name",
        "last_name",
        "email",
        "telephone",
        "is_staff",
    )

    fieldsets = UserAdmin.fieldsets + (
        (
            "Informations complémentaires",
            {
                "fields": (
                    "telephone",
                    "photo",
                    "adresse",
                )
            },
        ),
    )
