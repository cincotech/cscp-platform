from accounts.models import Membre
from django.db import models
from tontines.models import Tontine


class Adhesion(models.Model):
    class Statut(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        SUSPENDUE = 'SUSPENDUE', 'Suspendue'
        INACTIVE = 'INACTIVE', 'Inactive'

    tontine = models.ForeignKey(
        Tontine, on_delete=models.CASCADE, related_name='adhesions'
    )
    membre = models.ForeignKey(
        Membre, on_delete=models.CASCADE, related_name='adhesions'
    )
    date_adhesion = models.DateField(auto_now_add=True)
    statut = models.CharField(
        max_length=20, choices=Statut.choices, default=Statut.ACTIVE
    )

    class Meta:
        unique_together = ('tontine', 'membre')

    def __str__(self):
        return f'{self.membre.utilisateur.get_full_name()} - {self.tontine.nom}'