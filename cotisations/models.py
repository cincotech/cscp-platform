from itertools import cycle

from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


from cycles.models import Cycle
from accounts.models import Membre
from cycles.models import EngagementMembreCycle
from cycles.models import AffectationRole


class SeanceCotisation(models.Model):
    """
    Une séance représente une journée de collecte
    des cotisations pour un cycle.
    """

    cycle = models.ForeignKey(
        Cycle,
        on_delete=models.CASCADE,
        related_name="seances_cotisations"
    )

    numero_seance = models.PositiveIntegerField()

    date_seance = models.DateField(
        default=timezone.now
    )

    ouverte = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )


    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "cycle",
                    "numero_seance"
                ],
                name="unique_seance_cycle"
            )
        ]


    def clean(self):

        if not self.cycle_id:
            return


        if self.cycle.statut != Cycle.StatutCycle.EN_COURS:

            raise ValidationError(
                "Les cotisations ne peuvent être enregistrées "
                "que dans un cycle en cours."
            )


    def __str__(self):

        return (
            f"{self.cycle} - "
            f"Séance {self.numero_seance}"
        )



class Cotisation(models.Model):


    class Statut(models.TextChoices):

        PAYE = "PAYE", "Payée"

        PARTIEL = "PARTIEL", "Partielle"

        IMPAYE = "IMPAYE", "Impayée"



    seance = models.ForeignKey(

        SeanceCotisation,

        on_delete=models.CASCADE,

        related_name="cotisations"

    )


    membre = models.ForeignKey(

        Membre,

        on_delete=models.PROTECT,

        related_name="cotisations"

    )


    montant_attendu = models.DecimalField(

        max_digits=12,

        decimal_places=2

    )


    montant_paye = models.DecimalField(

        max_digits=12,

        decimal_places=2

    )


    statut = models.CharField(

        max_length=20,

        choices=Statut.choices,

        default=Statut.PAYE

    )


    date_paiement = models.DateField(

        default=timezone.now

    )


    enregistre_par = models.ForeignKey(

        Membre,

        on_delete=models.PROTECT,

        related_name="cotisations_enregistrees"

    )


    created_at = models.DateTimeField(

        auto_now_add=True

    )



    def clean(self):


        cycle = self.seance.cycle



        # Vérifier engagement

        engagement = EngagementMembreCycle.objects.filter(

            cycle=cycle,

            membre=self.membre

        ).first()



        if not engagement:

            raise ValidationError(

                "Ce membre n'est pas engagé dans ce cycle."

            )



        # Vérifier caissier

        role = AffectationRole.objects.filter(

            cycle=cycle,

            membre=self.enregistre_par,

            role=AffectationRole.RoleCycle.CAISSIER

        ).exists()



        if not role:

            raise ValidationError(

                "Seul le caissier du cycle peut enregistrer "
                "une cotisation."

            )



        if self.montant_paye <= 0:

            raise ValidationError(

                "Le montant payé doit être supérieur à zéro."

            )



    def save(self,*args,**kwargs):


        self.full_clean()


        if self.montant_paye >= self.montant_attendu:

            self.statut = self.Statut.PAYE


        else:

            self.statut = self.Statut.PARTIEL



        super().save(*args,**kwargs)



    def __str__(self):

        return (
            f"{self.membre.nom_complet} - "
            f"{self.montant_paye}"
        )

class Recu(models.Model):

    cotisation = models.OneToOneField(
        Cotisation,
        on_delete=models.CASCADE,
        related_name="recu"
    )


    numero = models.CharField(
        max_length=50,
        unique=True
    )


    date_generation = models.DateTimeField(
        default=timezone.now
    )


    def save(self, *args, **kwargs):

        if not self.numero:

            self.numero = (
                f"REC-{uuid.uuid4().hex[:8].upper()}"
            )

        super().save(*args, **kwargs)



    def __str__(self):

        return self.numero