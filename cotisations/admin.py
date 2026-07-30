from django.contrib import admin
from cotisations.models import Cotisation

# Register your models here.
@admin.register(Cotisation)
class CotisationAdmin(admin.ModelAdmin):
    list_display = ( "adhesion", "cycle", "enregistre_par", "type_cotisation", "montant", "date_cotisation","numero_recu")
    list_filter = ("adhesion","cycle")
    search_fields = ("adhesion", "date_cotisation")
    ordering = ("-date_cotisation",)    
