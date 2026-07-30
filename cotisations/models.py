from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
import uuid

from adhesions.models import Adhesion 
from cycles.models import Cycle, AffectationRole


class TypeCotisation(models.TextChoices):
    EPARGNE = "EPARGNE", "Cotisation d'Épargne"
    SOLIDARITE = "SOLIDARITE", "Fonds de Solidarité / Secours"
    AMENDE = "AMENDE", "Amende / Pénalité"
    EXTRAORDINAIRE = "EXTRAORDINAIRE", "Cotisation Extraordinaire"


class Cotisation(models.Model): 
    cycle = models.ForeignKey(
        'cycles.Cycle',
        on_delete=models.CASCADE,
        related_name="cotisations",
        verbose_name="Cycle"
    )
      # Traçabilité du bureau : Qui a enregistré la cotisation ?
    enregistre_par = models.ForeignKey(
        'cycles.AffectationRole',
        on_delete=models.PROTECT,
        null=True, blank=True,
        related_name="cotisations_encaissees",
        verbose_name="Percepteur / Caissier"
    )
    
    adhesion = models.ForeignKey( 
        Adhesion, 
        on_delete=models.CASCADE,
        related_name="cotisations",
        verbose_name="Membre cotisant"
    ) 
    
    valide = models.BooleanField(
        default=True, # ou False si workflow à deux étapes (Saisie -> Validation)
        verbose_name="Validé par le trésorier"
    )
    valide_par = models.ForeignKey(
        AffectationRole,
        on_delete=models.PROTECT,
        null=True, blank=True,
        related_name="cotisations_validees",
        verbose_name="Trésorier valideur"
    )

    type_cotisation = models.CharField(
        max_length=30,
        choices=TypeCotisation.choices,
        default=TypeCotisation.EPARGNE,
        verbose_name="Type de cotisation"
    )

    montant = models.DecimalField( 
        max_digits=15, 
        decimal_places=2,
        verbose_name="Montant cotisé"
    ) 
    
    date_cotisation = models.DateField(
        default=timezone.now,
        verbose_name="Date de cotisation"
    ) 
    
    numero_recu = models.CharField( 
        max_length=50, 
        unique=True,
        editable=False,  # Généré automatiquement
        verbose_name="Numéro de reçu"
    ) 
    
    observation = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Remarque / Observation"
    )

    class Meta:
        verbose_name = "Cotisation"
        verbose_name_plural = "Cotisations"
        ordering = ['-date_cotisation', '-id']


    def __str__(self): 
        return f"{self.numero_recu} - {self.adhesion.membre} ({self.montant} BIF)"
    
    def clean(self):
        # R2 : Validation du cycle actif
        if self.cycle and self.cycle.statut != 'ACTIF': # Ajuster selon votre choix dans Cycle (ex: Cycle.Statut.ACTIF)
            raise ValidationError("Les cotisations ne sont autorisées que sur un cycle actif.")

        # Vérification de la cohérence de l'adhésion avec le cycle/tontine
        if self.adhesion and self.cycle:
            if self.adhesion.tontine != self.cycle.tontine:
                raise ValidationError("Ce membre n'appartient pas à la tontine de ce cycle.")

    def save(self, *args, **kwargs):
        # R8 : Immuabilité — blocage de la mise à jour d'un reçu existant
        if self.pk:
            raise ValidationError("Un reçu de cotisation validé est immuable et ne peut pas être modifié.")
            
        if not self.numero_recu:
            date_str = timezone.now().strftime("%Y%m%d")
            unique_id = str(uuid.uuid4().hex[:6]).upper()
            self.numero_recu = f"REC-{date_str}-{unique_id}"
            
        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        # R8 : Immuabilité — interdiction de supprimer un reçu
        raise ValidationError("Un reçu de cotisation ne peut pas être supprimé.")