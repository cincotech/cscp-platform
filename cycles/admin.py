from django.contrib import admin
from .models import Cycle, AffectationRole


@admin.register(Cycle)
class CycleAdmin(admin.ModelAdmin):
    list_display = ("tontine", "numero_cycle", "date_debut", "date_fin_prevue", "date_fin_effective", "statut")
    list_filter = ("tontine", "statut")
    search_fields = ("tontine__nom", "numero_cycle")
    ordering = ("tontine", "-numero_cycle")


@admin.register(AffectationRole)
class AffectationRoleAdmin(admin.ModelAdmin):
    list_display = ("membre", "role", "cycle",)
    list_filter = ("membre", "role", "cycle")
    search_fields = (
        "adhesion__membre__utilisateur__username",
        "adhesion__membre__utilisateur__first_name",
        "adhesion__membre__utilisateur__last_name",
        "role__libelle"
    )

    @admin.display(description="Membre")
    def get_membre(self, obj):
        return obj.adhesion.membre