from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

from accounts.models import Membre
from tontines.models import Tontine
from adhesions.models import Adhesion

from decimal import Decimal

class Cycle(models.Model):

    class StatutCycle(models.TextChoices):
        PLANIFIE = "PLANIFIE", "Planifié"
        EN_COURS = "EN_COURS", "En cours"
        CLOTURE = "CLOTURE", "Clôturé"

    tontine = models.ForeignKey(
        Tontine,
        on_delete=models.CASCADE,
        related_name="cycles"
    )

    numero_cycle = models.PositiveIntegerField(
        verbose_name="Numéro du cycle"
    )

    nom = models.CharField(
        max_length=100,
        blank=True
    )

    date_debut = models.DateField()

    date_fin_prevue = models.DateField()

    date_fin_effective = models.DateField(
        null=True,
        blank=True
    )

    statut = models.CharField(
        max_length=20,
        choices=StatutCycle.choices,
        default=StatutCycle.PLANIFIE
    )

    valeur_part = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=5000
    )

    taux_interet_pret = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=5
    )
    
    valide = models.BooleanField(
        default=False,
        verbose_name="Cycle validé"
    )

    date_validation = models.DateTimeField(
        null=True,
        blank=True
    )

    date_demarrage = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-numero_cycle"]

        constraints = [
            models.UniqueConstraint(
                fields=["tontine", "numero_cycle"],
                name="unique_cycle_tontine"
            )
        ]

    def clean(self):
        if self.date_fin_prevue <= self.date_debut:
            raise ValidationError(
                "La date de fin doit être postérieure à la date de début."
            )

        if self.statut == self.StatutCycle.EN_COURS:
            existe = Cycle.objects.filter(
                tontine=self.tontine,
                statut=self.StatutCycle.EN_COURS
            ).exclude(pk=self.pk)

            if existe.exists():
                raise ValidationError(
                        "Cette tontine possède déjà un cycle en cours."
                )
        
        if self.pk:
            ancien = Cycle.objects.get(pk=self.pk)
            if ancien.valide:
                champs = [
                    "date_debut",
                    "date_fin_prevue",
                    "valeur_part",
                    "taux_interet_pret"
                ]

                for champ in champs:
                    if getattr(ancien, champ) != getattr(self, champ):
                        raise ValidationError(
                            "Cycle déjà validé."
                        )

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def demarrer(self):

        if self.statut != self.StatutCycle.PLANIFIE:
            raise ValidationError(
                "Seul un cycle planifié peut être démarré."
            )

        self.statut = self.StatutCycle.EN_COURS
        self.save()

    def cloturer(self):

        if self.statut != self.StatutCycle.EN_COURS:
            raise ValidationError(
                "Seul un cycle en cours peut être clôturé."
            )

        self.statut = self.StatutCycle.CLOTURE
        self.date_fin_effective = timezone.now().date()
        self.save()

    @property
    def nombre_membres(self):
        return self.engagements.count()

    @property
    def total_parts(self):
        return (
            self.engagements.aggregate(
                total=models.Sum("nombre_parts")
            )["total"] or 0
        )

    @property
    def montant_total_attendu(self):
        return Decimal(self.total_parts) * self.valeur_part

    @property
    def est_actif(self):
        return self.statut == self.StatutCycle.EN_COURS

    def __str__(self):

        return (
            f"{self.tontine.nom} - "
            f"Cycle {self.numero_cycle}"
        )    

class AffectationRole(models.Model):
    """
    Affectation d'un rôle à un membre
    pendant un cycle donné.
    """

    class RoleCycle(models.TextChoices):
        PRESIDENT = "PRESIDENT", "Président"
        VICE_PRESIDENT = "VICE_PRESIDENT", "Vice-président"
        SECRETAIRE = "SECRETAIRE", "Secrétaire"
        CAISSIER = "CAISSIER", "Caissier"
        CREDIT = "CREDIT", "Responsable crédits"
        COMMISSAIRE = "COMMISSAIRE", "Commissaire aux comptes"

    cycle = models.ForeignKey(
        Cycle,
        on_delete=models.CASCADE,
        related_name="affectations_roles"
    )

    membre = models.ForeignKey(
        Membre,
        on_delete=models.CASCADE,
        related_name="roles_cycles"
    )

    role = models.CharField(
        max_length=30,
        choices=RoleCycle.choices
    )

    date_affectation = models.DateField(
        default=timezone.now
    )

    class Meta:
        verbose_name = "Affectation de rôle"
        verbose_name_plural = "Affectations de rôles"

        constraints = [
            models.UniqueConstraint(
                fields=["cycle", "membre", "role"],
                name="unique_role_cycle"
            )
        ]

    def clean(self):

        if not Adhesion.objects.filter(
            tontine=self.cycle.tontine,
            membre=self.membre,
            statut=Adhesion.Statut.ACTIVE
        ).exists():

            raise ValidationError(
                "Ce membre n'est pas actif dans cette tontine."
            )

        if self.cycle.statut == Cycle.StatutCycle.CLOTURE:
            raise ValidationError(
                "Impossible d'affecter un rôle dans un cycle clôturé."
            )
        if self.cycle.valide:
            raise ValidationError(
                "Les rôles ne peuvent plus être modifiés."
        )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):

        nom = (
            self.membre.utilisateur.get_full_name()
            or self.membre.utilisateur.username
        )

        return f"{nom} - {self.get_role_display()}"
    

        
class EngagementMembreCycle(models.Model):
    """
    Engagement financier d'un membre
    pendant un cycle donné.
    """

    cycle = models.ForeignKey(
        Cycle,
        on_delete=models.CASCADE,
        related_name="engagements"
    )

    membre = models.ForeignKey(
        Membre,
        on_delete=models.CASCADE,
        related_name="engagements_cycles"
    )

    nombre_parts = models.PositiveIntegerField(
        default=1,
        verbose_name="Nombre de parts"
    )

    montant_fixe_engagement = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Montant fixe"
    )

    date_engagement = models.DateField(
        default=timezone.now
    )
    
    

    class Meta:
        verbose_name = "Engagement membre"
        verbose_name_plural = "Engagements membres"

        constraints = [
            models.UniqueConstraint(
                fields=["cycle", "membre"],
                name="unique_engagement_cycle"
            )
        ]

    def clean(self):

        if not Adhesion.objects.filter(
            tontine=self.cycle.tontine,
            membre=self.membre,
            statut=Adhesion.Statut.ACTIVE
        ).exists():

            raise ValidationError(
                "Ce membre ne possède pas une adhésion active."
            )

        if self.cycle.statut == Cycle.StatutCycle.CLOTURE:
            raise ValidationError(
                "Impossible de modifier un cycle clôturé."
            )

        if self.nombre_parts < 1:
            raise ValidationError(
                "Le nombre de parts doit être supérieur à zéro."
            )
        if self.cycle.valide:
            raise ValidationError(
                "Ce cycle est déjà validé."
        )

    def save(self, *args, **kwargs):

        # Calcul automatique du montant
        self.montant_fixe_engagement = (
            self.nombre_parts * self.cycle.valeur_part
        )

        # Validation métier
        self.full_clean()

        super().save(*args, **kwargs)

    @property
    def montant_total(self):
        return self.nombre_parts * self.cycle.valeur_part

    def __str__(self):

        nom = (
            self.membre.utilisateur.get_full_name()
            or self.membre.utilisateur.username
        )

        return (
            f"{nom} - "
            f"Cycle {self.cycle.numero_cycle} - "
            f"{self.nombre_parts} part(s)"
        )