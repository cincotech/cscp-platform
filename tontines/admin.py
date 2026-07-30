from django.contrib import admin
from .models import Tontine


@admin.register(Tontine)
class TontineAdmin(admin.ModelAdmin):
    list_display = (
        "nom", 
        "code_tontine", 
        "ville", 
        "gestionnaire", 
        "statut", 
        "get_nombre_membres",
        "date_creation"
    )
    list_filter = ("statut", "ville", "date_creation")
    search_fields = ("nom", "code_tontine", "ville", "gestionnaire__username")
    ordering = ("nom",)
    readonly_fields = ("code_tontine",)
    
    actions = ["activer_tontines", "suspendre_tontines"]

    @admin.display(description="Membres adhésion")
    def get_nombre_membres(self, obj):
        # Compte le nombre d'adhésions actives liées à cette tontine
        return obj.adhesions.filter(statut="ACTIVE").count()

    @admin.action(description="Activer les tontines sélectionnées")
    def activer_tontines(self, request, queryset):
        count = queryset.update(statut=Tontine.Statut.ACTIVE)
        self.message_user(request, f"{count} tontine(s) activée(s).")

    @admin.action(description="Suspendre les tontines sélectionnées")
    def suspendre_tontines(self, request, queryset):
        count = queryset.update(statut=Tontine.Statut.SUSPENDUE)
        self.message_user(request, f"{count} tontine(s) suspendue(s).")