import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.exceptions import ValidationError


class Tontine(models.Model): 
    class Statut(models.TextChoices): 
        ACTIVE = "ACTIVE", "Active" 
        SUSPENDUE = "SUSPENDUE", "Suspendue" 
        FERMEE = "FERMEE", "Fermée" 

    nom = models.CharField(
        max_length=100, 
        unique=True, 
        verbose_name="Nom de la tontine"
    ) 
    
    code_tontine = models.CharField(
        max_length=20, 
        unique=True, 
        blank=True,  # Auto-généré à la création
        verbose_name="Code de la tontine"
    )
    
    ville = models.CharField(
        max_length=100, 
        blank=True,
        verbose_name="Ville / Localité"
    ) 
    
    description = models.TextField(
        blank=True, 
        verbose_name="Description"
    ) 
    
    date_creation = models.DateField(
        default=timezone.now, 
        verbose_name="Date de création"
    ) 
    
    statut = models.CharField(
        max_length=15, 
        choices=Statut.choices, 
        default=Statut.ACTIVE, 
        verbose_name="Statut"
    ) 

    # Sécurité : SET_NULL préserve la tontine si l'utilisateur créateur est supprimé
    gestionnaire = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tontines_gerees",
        verbose_name="Gestionnaire / Créateur"
    )
    
    

    class Meta: 
        verbose_name = "Tontine" 
        verbose_name_plural = "Tontines" 
        ordering = ["nom"] 

    def clean(self):
        # Empêche la fermeture de la tontine si un cycle est encore ouvert
        if self.statut == self.Statut.FERMEE and self.pk:
            cycles_ouverts = self.cycles.filter(statut='OUVERT').exists()
            if cycles_ouverts:
                raise ValidationError(
                    "Impossible de fermer la tontine tant qu'un cycle est encore ouvert."
                )

    def save(self, *args, **kwargs):
        # Auto-génération du code_tontine si non renseigné
        if not self.code_tontine:
            date_str = timezone.now().strftime("%Y")
            unique_suffix = str(uuid.uuid4().hex[:4]).upper()
            self.code_tontine = f"TNT-{date_str}-{unique_suffix}"
            
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self): 
        return f"{self.nom} ({self.code_tontine})"