from django.contrib import admin
from .models import DemandePret, VoteCredit, Pret, Remboursement


@admin.register(DemandePret)
class DemandePretAdmin(admin.ModelAdmin):
    list_display = (
        "id", 
        "adhesion", 
        "cycle", 
        "montant_demande", 
        "duree_mois", 
        "date_demande", 
        "statut"
    )
    list_filter = ("statut", "cycle", "date_demande")
    search_fields = (
        "adhesion__membre__utilisateur__first_name",
        "adhesion__membre__utilisateur__last_name",
        "adhesion__membre__utilisateur__username",
        "motif"
    )
    ordering = ("-date_demande",)
    date_hierarchy = "date_demande"
    actions = ["approuver_demandes"]

    @admin.action(description="Marquer les demandes sélectionnées comme approuvées")
    def approuver_demandes(self, request, queryset):
        count = queryset.update(statut=DemandePret.Statut.APPROUVEE)
        self.message_user(request, f"{count} demande(s) de prêt approuvée(s).")


@admin.register(VoteCredit)
class VoteCreditAdmin(admin.ModelAdmin):
    list_display = ("demande_pret", "voteur", "decision", "date_vote", "commentaire")
    list_filter = ("decision", "date_vote")
    search_fields = (
        "voteur__membre__utilisateur__first_name",
        "voteur__membre__utilisateur__last_name",
        "demande_pret__id"
    )
    ordering = ("-date_vote",)


@admin.register(Pret)
class PretAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "get_membre",
        "montant_capital",
        "taux_interet",
        "total_a_rembourser",
        "solde_restant",
        "date_deblocage",
        "date_echeance",
        "statut"
    )
    list_filter = ("statut", "date_deblocage", "date_echeance")
    search_fields = (
        "demande_pret__adhesion__membre__utilisateur__first_name",
        "demande_pret__adhesion__membre__utilisateur__last_name",
        "demande_pret__adhesion__membre__utilisateur__username",
    )
    ordering = ("-date_deblocage",)
    
    # Empêche la modification manuelle des calculs automatiques
    readonly_fields = ("montant_interet", "total_a_rembourser", "solde_restant")

    @admin.display(description="Membre emprunteur")
    def get_membre(self, obj):
        return obj.demande_pret.adhesion.membre


@admin.register(Remboursement)
class RemboursementAdmin(admin.ModelAdmin):
    list_display = (
        "numero_recu", 
        "get_emprunteur", 
        "pret", 
        "montant", 
        "date_remboursement", 
        "enregistre_par"
    )
    list_filter = ("date_remboursement",)
    search_fields = (
        "numero_recu", 
        "pret__demande_pret__adhesion__membre__utilisateur__first_name",
        "pret__demande_pret__adhesion__membre__utilisateur__last_name",
    )
    ordering = ("-date_remboursement",)
    
    # Le numéro de reçu étant auto-généré, on le laisse en readonly
    readonly_fields = ("numero_recu",)

    @admin.display(description="Membre emprunteur")
    def get_emprunteur(self, obj):
        return obj.pret.demande_pret.adhesion.membre