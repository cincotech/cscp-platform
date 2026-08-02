from django.contrib import admin

from .models import (
    SeanceCotisation,
    Cotisation
)



@admin.register(SeanceCotisation)
class SeanceCotisationAdmin(admin.ModelAdmin):

    list_display = (

        "cycle",
        "numero_seance",
        "date_seance",
        "ouverte"

    )



@admin.register(Cotisation)
class CotisationAdmin(admin.ModelAdmin):

    list_display = (

        "membre",
        "seance",
        "montant_paye",
        "statut",
        "date_paiement"

    )


    list_filter = (

        "statut",

    )