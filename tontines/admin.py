from django.contrib import admin
from .models import Tontine


@admin.register(Tontine)
class TontineAdmin(admin.ModelAdmin):

    list_display = (
        "nom",
        "code_tontine",
        "ville",
        "montant_cotisation",
        "frequence",
        "nombre_membres",
        "statut",
        "date_creation",
    )

    list_filter = (
        "statut",
        "frequence",
        "ville",
        "date_creation",
    )

    search_fields = (
        "nom",
        "code_tontine",
        "ville",
        "adresse",
    )

    readonly_fields = (
        "code_tontine",
        "date_creation",
        "nombre_membres",
    )

    fieldsets = (
        (
            "Informations générales",
            {
                "fields": (
                    "nom",
                    "code_tontine",
                    "description",
                    "statut",
                )
            },
        ),

        (
            "Localisation",
            {
                "fields": (
                    "ville",
                    "adresse",
                )
            },
        ),

        (
            "Paramètres financiers",
            {
                "fields": (
                    "montant_cotisation",
                    "frequence",
                    "nombre_max_membres",
                )
            },
        ),

        (
            "Informations système",
            {
                "fields": (
                    "date_creation",
                    "nombre_membres",
                )
            },
        ),
    )


    def nombre_membres(self, obj):
        return obj.nombre_membres


    nombre_membres.short_description = "Membres actifs"