from django.db import models
from django.utils import timezone
import uuid
from django.core.exceptions import ValidationError

from adhesions.models import Adhesion 
from cycles.models import Cycle, AffectationRole


class DemandePret(models.Model): 
    class Statut(models.TextChoices): 
        EN_ATTENTE = "EN_ATTENTE", "En attente de vote" 
        APPROUVEE = "APPROUVEE", "Approuvée" 
        REJETEE = "REJETEE", "Rejetée" 
        ACCORDEE = "ACCORDEE", "Prêt débloqué"

    adhesion = models.ForeignKey( 
        Adhesion, 
        on_delete=models.CASCADE,
        related_name="demandes_pret",
        verbose_name="Membre demandeur"
    ) 
    cycle = models.ForeignKey( 
        Cycle, 
        on_delete=models.CASCADE,
        related_name="demandes_pret",
        verbose_name="Cycle"
    ) 
    montant_demande = models.DecimalField( 
        max_digits=15, 
        decimal_places=2,
        verbose_name="Montant demandé"
    ) 
    motif = models.TextField(verbose_name="Motif du prêt") 
    date_demande = models.DateField(
        default=timezone.now,
        verbose_name="Date de la demande"
    ) 
    duree_mois = models.PositiveIntegerField(
        default=1,
        verbose_name="Durée (en mois)"
    ) 
    statut = models.CharField( 
        max_length=20, 
        choices=Statut.choices, 
        default=Statut.EN_ATTENTE,
        verbose_name="Statut"
    ) 

    class Meta:
        verbose_name = "Demande de prêt"
        verbose_name_plural = "Demandes de prêt"
        ordering = ['-date_demande']

    def __str__(self): 
        return f"Demande #{self.id} - {self.adhesion.membre} ({self.montant_demande} BIF)" 
    
    def clean(self):
        # R3 : Pas de prêt si le cycle est GELÉ ou CLÔTURÉ
        if self.cycle and self.cycle.statut in ['GEL', 'CLOTURE']: # adaptez selon vos codes de statut Cycle
            raise ValidationError("Impossible de soumettre une demande de prêt sur un cycle gelé ou clôturé.")

        # R6 : Calcul du plafond d'emprunt basé sur l'épargne cumulée
        if self.adhesion and self.cycle and self.montant_demande:
            # Récupération du total des cotisations d'épargne validées du membre pour ce cycle
            from cotisations.models import Cotisation, TypeCotisation
            total_epargne = Cotisation.objects.filter(
                adhesion=self.adhesion,
                cycle=self.cycle,
                type_cotisation=TypeCotisation.EPARGNE
            ).aggregate(models.Sum('montant'))['montant__sum'] or 0

            # Exemple : plafond à 3x l'épargne (ou selon votre politique)
            ratio_max = 3 
            plafond = total_epargne * ratio_max
            if self.montant_demande > plafond:
                raise ValidationError(
                    f"Le montant demandé ({self.montant_demande} BIF) dépasse la capacité d'emprunt autorisée "
                    f"({plafond} BIF, basée sur une épargne de {total_epargne} BIF)."
                )

class VoteCredit(models.Model): 
    class Decision(models.TextChoices): 
        POUR = "POUR", "Pour" 
        CONTRE = "CONTRE", "Contre" 

    demande_pret = models.ForeignKey( 
        DemandePret, 
        on_delete=models.CASCADE,
        related_name="votes",
        verbose_name="Demande de prêt"
    ) 
    # C'est l'adhésion / le rôle du membre du comité qui vote
    voteur = models.ForeignKey( 
        Adhesion, 
        on_delete=models.CASCADE,
        related_name="votes_credits",
        verbose_name="Membre votant"
    ) 
    date_vote = models.DateField(default=timezone.now) 
    decision = models.CharField( 
        max_length=10, 
        choices=Decision.choices,
        verbose_name="Décision"
    ) 
    commentaire = models.TextField(blank=True, verbose_name="Commentaire / Motif") 

    class Meta: 
        verbose_name = "Vote de crédit"
        verbose_name_plural = "Votes de crédit"
        constraints = [ 
            models.UniqueConstraint( 
                fields=["demande_pret", "voteur"], 
                name="vote_unique_membre_comite" 
            ) 
        ]

    def __str__(self):
        return f"Vote {self.decision} par {self.voteur.membre} pour Prêt #{self.demande_pret.id}"
    
    def clean(self):
        # Vérifie si le voteur a bien le rôle de commissaire dans ce cycle
        if self.voteur and self.demande_pret:
            is_commissaire = AffectationRole.objects.filter(
                adhesion=self.voteur,
                cycle=self.demande_pret.cycle,
                role__code='COMMISSAIRE' # adaptez selon votre code de rôle
            ).exists()
            if not is_commissaire:
                raise ValidationError("Seul un membre du comité ayant le rôle de Commissaire aux comptes peut voter.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
        
        # R4 : Après enregistrement du vote, on vérifie si la demande atteint 2 votes "POUR"
        votes_pour = VoteCredit.objects.filter(
            demande_pret=self.demande_pret, 
            decision=VoteCredit.Decision.POUR
        ).count()

        if votes_pour >= 2 and self.demande_pret.statut == DemandePret.Statut.EN_ATTENTE:
            self.demande_pret.statut = DemandePret.Statut.APPROUVEE
            self.demande_pret.save()

class Pret(models.Model): 
    class Statut(models.TextChoices): 
        EN_COURS = "EN_COURS", "En cours de remboursement" 
        EN_RETARD = "EN_RETARD", "En retard de paiement"
        REMBOURSE = "REMBOURSE", "Totalement remboursé" 

    demande_pret = models.OneToOneField( 
        DemandePret, 
        on_delete=models.PROTECT,
        related_name="pret_associe",
        verbose_name="Demande d'origine"
    ) 
    montant_capital = models.DecimalField( 
        max_digits=15, 
        decimal_places=2,
        verbose_name="Capital accordé"
    ) 
    taux_interet = models.DecimalField( 
        max_digits=5, 
        decimal_places=2,
        help_text="Taux en pourcentage (ex: 5 pour 5%)",
        verbose_name="Taux d'intérêt (%)"
    ) 
    montant_interet = models.DecimalField( 
        max_digits=15, 
        decimal_places=2,
        verbose_name="Total intérêts à payer"
    ) 
    total_a_rembourser = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="Total dû (Capital + Intérêts)"
    )
    solde_restant = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="Solde restant à payer"
    )
    
    date_deblocage = models.DateField(
        default=timezone.now,
        verbose_name="Date de déblocage"
    ) 
    date_echeance = models.DateField(verbose_name="Date d'échéance") 
    
    statut = models.CharField( 
        max_length=20, 
        choices=Statut.choices,
        default=Statut.EN_COURS,
        verbose_name="Statut du prêt"
    ) 

    class Meta:
        verbose_name = "Prêt"
        verbose_name_plural = "Prêts"

    def clean(self):
        # R7 : La date d'échéance ne doit pas dépasser la fin du cycle
        if self.date_echeance and self.demande_pret and self.demande_pret.cycle.date_fin:
            if self.date_echeance > self.demande_pret.cycle.date_fin:
                raise ValidationError(
                    f"La date d'échéance ({self.date_echeance}) ne peut pas dépasser la date de fin du cycle "
                    f"({self.demande_pret.cycle.date_fin})."
                )

    def save(self, *args, **kwargs):
        if not self.pk:
            self.montant_interet = (self.montant_capital * self.taux_interet) / 100
            self.total_a_rembourser = self.montant_capital + self.montant_interet
            self.solde_restant = self.total_a_rembourser
            
            # Passe la demande de prêt à l'état ACCORDEE
            self.demande_pret.statut = DemandePret.Statut.ACCORDEE
            self.demande_pret.save()

        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self): 
        return f"Prêt #{self.id} - {self.demande_pret.adhesion.membre} (Reste: {self.solde_restant} BIF)" 
    

class Remboursement(models.Model): 
    pret = models.ForeignKey( 
        Pret, 
        on_delete=models.CASCADE,
        related_name="remboursements",
        verbose_name="Prêt concerné"
    ) 
    enregistre_par = models.ForeignKey( 
        AffectationRole, 
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="remboursements_encaisses",
        verbose_name="Percepteur / Caissier"
    ) 
    montant = models.DecimalField( 
        max_digits=15, 
        decimal_places=2,
        verbose_name="Montant remboursé"
    ) 
    date_remboursement = models.DateField(
        default=timezone.now,
        verbose_name="Date du remboursement"
    ) 
    numero_recu = models.CharField( 
        max_length=50, 
        unique=True,
        editable=False,
        verbose_name="Numéro de reçu"
    ) 

    class Meta:
        verbose_name = "Remboursement"
        verbose_name_plural = "Remboursements"
        ordering = ['-date_remboursement']

    def save(self, *args, **kwargs):
        # R8 : Bloque la modification
        if self.pk:
            raise ValidationError("Un reçu de remboursement est immuable et ne peut pas être modifié.")

        if not self.numero_recu:
            date_str = timezone.now().strftime("%Y%m%d")
            unique_id = str(uuid.uuid4().hex[:6]).upper()
            self.numero_recu = f"REM-{date_str}-{unique_id}"

        self.full_clean()
        super().save(*args, **kwargs)

        # Déduction automatique sur le solde du prêt
        pret = self.pret
        pret.solde_restant -= self.montant
        if pret.solde_restant <= 0:
            pret.solde_restant = 0
            pret.statut = Pret.Statut.REMBOURSE
        pret.save()

    def delete(self, *args, **kwargs):
        # R8 : Interdiction de supprimer
        raise ValidationError("Un reçu de remboursement ne peut pas être supprimé.")

    def __str__(self): 
        return f"Remboursement {self.numero_recu} ({self.montant} BIF)"