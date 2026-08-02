from django.contrib import admin
from .models import Membre


@admin.register(Membre)
class MembreAdmin(admin.ModelAdmin):

    list_display = (
        "utilisateur",
        "telephone",
        "sexe",
        "date_creation"
    )

    search_fields = (
        "utilisateur__username",
        "utilisateur__first_name",
        "utilisateur__last_name",
        "telephone"
    )