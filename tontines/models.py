import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError

from accounts.models import Membre



class Tontine(models.Model):
    class Statut(models.TextChoices):

        ACTIVE = "ACTIVE", "Active"

        SUSPENDUE = "SUSPENDUE", "Suspendue"

        FERMEE = "FERMEE", "Fermée"


    createur = models.ForeignKey(
        Membre,
        on_delete=models.PROTECT,
        related_name="tontines_creees"
    )
    
    nom = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Nom de la tontine"
    )


    code_tontine = models.CharField(
        max_length=20,
        unique=True,
        blank=True
    )


    ville = models.CharField(
        max_length=100,
        blank=True
    )


    adresse = models.CharField(
        max_length=255,
        blank=True
    )


    description = models.TextField(
        blank=True
    )


    montant_cotisation = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )


    frequence = models.CharField(
        max_length=20,
        default="MENSUELLE"
    )


    nombre_max_membres = models.PositiveIntegerField(
        default=0
    )


    date_creation = models.DateField(
        default=timezone.now
    )


    statut = models.CharField(
        max_length=15,
        choices=Statut.choices,
        default=Statut.ACTIVE
    )



    class Meta:

        verbose_name = "Tontine"

        verbose_name_plural = "Tontines"

        ordering = ["nom"]



    def save(self,*args,**kwargs):

        if not self.code_tontine:

            self.code_tontine = (
                f"TNT-{timezone.now().year}-"
                f"{uuid.uuid4().hex[:5].upper()}"
            )

        super().save(*args,**kwargs)



    @property
    def nombre_membres(self):

        return self.adhesions.filter(
            statut="ACTIVE"
        ).count()



    def __str__(self):

        return self.nom