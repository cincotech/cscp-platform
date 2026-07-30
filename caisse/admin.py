from django.contrib import admin

from caisse.models import TransactionCaisse
# Register your models here.

@admin.register(TransactionCaisse)
class TransactionCaisseAdmin(admin.ModelAdmin): 
    list_display = ("id", "adhesion", "cotisation", "pret", "remboursement", "date_transaction", "montant", "type_transaction", "libelle", "solde_apres_operation") 
    list_filter = ("type_transaction",) 
    search_fields = ("adhesion__id", "cotisation__id", "pret__id", "remboursement__id", "libelle") 
    ordering = ("-date_transaction",)
