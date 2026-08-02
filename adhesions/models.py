from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError

from accounts.models import Membre
from tontines.models import Tontine



class Adhesion(models.Model):


    class Statut(models.TextChoices):

        ACTIVE = "ACTIVE", "Active"

        SUSPENDUE = "SUSPENDUE", "Suspendue"

        INACTIVE = "INACTIVE", "Inactive"



    class Role(models.TextChoices):

        PRESIDENT = "PRESIDENT", "Président"

        ADMINISTRATEUR = "ADMINISTRATEUR", "Administrateur"

        CAISSIER = "CAISSIER", "Caissier"

        SECRETAIRE = "SECRETAIRE", "Secrétaire"

        MEMBRE = "MEMBRE", "Membre"



    tontine = models.ForeignKey(
        Tontine,
        on_delete=models.CASCADE,
        related_name="adhesions"
    )


    membre = models.ForeignKey(
        Membre,
        on_delete=models.CASCADE,
        related_name="adhesions"
    )


    role = models.CharField(
    max_length=20,
    choices=Role.choices,
    default=Role.MEMBRE
    )  


    date_adhesion = models.DateField(
        default=timezone.now
    )


    statut = models.CharField(
        max_length=20,
        choices=Statut.choices,
        default=Statut.ACTIVE
    )


    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "tontine",
                    "membre"
                ],
                name="unique_adhesion"
            )
        ]


    def clean(self):

        if self.role == self.Role.PRESIDENT:

            president_exists = Adhesion.objects.filter(
                tontine=self.tontine,
                role=self.Role.PRESIDENT
            ).exclude(
                id=self.id
            ).exists()


            if president_exists:
                raise ValidationError(
                    "Cette tontine possède déjà un président."
                )


    def __str__(self):

        return (
            f"{self.membre.utilisateur.get_full_name()} "
            f"- {self.tontine.nom}"
        )