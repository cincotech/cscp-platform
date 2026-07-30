from accounts.models import Membre, Role
from django.core.exceptions import ValidationError
from django.db import models
from tontines.models import Tontine


class Cycle(models.Model):
    class StatutCycle(models.TextChoices):
        PLANIFIE = 'PLANIFIE', 'Planifié'
        EN_COURS = 'EN_COURS', 'En cours'
        CLOTURE = 'CLOTURE', 'Clôturé'

    tontine = models.ForeignKey(
        Tontine, on_delete=models.CASCADE, related_name='cycles'
    )
    numero_cycle = models.PositiveIntegerField(verbose_name='Numéro du cycle')
    nom = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Nom du cycle',
        help_text='Ex: Cycle Annuel 2026',
    )

    date_debut = models.DateField(verbose_name='Date de début')
    date_fin_prevue = models.DateField(verbose_name='Date de fin prévue')
    date_fin_effective = models.DateField(
        null=True, blank=True, verbose_name='Date de clôture réelle'
    )

    statut = models.CharField(
        max_length=20,
        choices=StatutCycle.choices,
        default=StatutCycle.PLANIFIE,
        verbose_name='Statut',
    )

    valeur_part = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=5000,
        verbose_name="Valeur d'une part (FBU)",
    )
    taux_interet_pret = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=5.0,
        verbose_name="Taux d'intérêt (%)",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Cycle'
        verbose_name_plural = 'Cycles'
        ordering = ['-numero_cycle']
        unique_together = ('tontine', 'numero_cycle')

    def __str__(self):
        return f'{self.tontine.nom} - {self.nom or self.numero_cycle}'

    def clean(self):
        if self.statut == self.StatutCycle.EN_COURS:
            cycles_en_cours = Cycle.objects.filter(
                tontine=self.tontine, statut=self.StatutCycle.EN_COURS
            ).exclude(id=self.id)
            if cycles_en_cours.exists():
                raise ValidationError(
                    'Un cycle est déjà en cours pour cette tontine.'
                )


class AffectationRole(models.Model):
    """Attribue un rôle (Caissier, Agent de crédit...) à un membre pour un cycle donné"""

    cycle = models.ForeignKey(
        Cycle, on_delete=models.CASCADE, related_name='affectations_roles'
    )
    membre = models.ForeignKey(
        Membre, on_delete=models.CASCADE, related_name='roles_cycles'
    )
    role = models.ForeignKey(
        Role, on_delete=models.CASCADE, related_name='affectations'
    )

    class Meta:
        unique_together = ('cycle', 'membre', 'role')
        verbose_name = 'Affectation de rôle'
        verbose_name_plural = 'Affectations de rôles'

    def __str__(self):
        return f'{self.membre.utilisateur.get_full_name()} -> {self.role.libelle} ({self.cycle})'


class EngagementMembreCycle(models.Model):
    """Stocke l'engagement financier FIXE d'un membre pour toute la durée du cycle"""

    cycle = models.ForeignKey(
        Cycle, on_delete=models.CASCADE, related_name='engagements'
    )
    membre = models.ForeignKey(
        Membre, on_delete=models.CASCADE, related_name='engagements_cycle'
    )
    nombre_parts = models.PositiveIntegerField(
        default=1, verbose_name='Nombre de parts souscrites'
    )
    montant_fixe_engagement = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name='Montant fixe de cotisation',
    )

    class Meta:
        unique_together = ('cycle', 'membre')

    def save(self, *args, **kwargs):
        # Calcule et verrouille le montant fixe selon la valeur de la part du cycle
        if self.cycle and self.cycle.valeur_part:
            self.montant_fixe_engagement = (
                self.nombre_parts * self.cycle.valeur_part
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.membre.utilisateur.get_full_name()} : {self.montant_fixe_engagement} FBU'