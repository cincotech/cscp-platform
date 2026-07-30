from django.core.exceptions import ValidationError
from django.db import models
from adhesions.models import Adhesion 
from cycles.models import Cycle
from cotisations.models import Cotisation 
from credits.models import Pret, Remboursement

class TransactionCaisse(models.Model): 
    
    class TypeTransaction(models.TextChoices): 
        COTISATION = "COTISATION", "Cotisation" 
        PRET = "PRET", "Octroi de Prêt" 
        REMBOURSEMENT = "REMBOURSEMENT", "Remboursement de Prêt" 
        AMENDE = "AMENDE", "Amende / Pénalité"
        AUTRE_ENTREE = "AUTRE_ENTREE", "Autre Entrée"
        AUTRE_SORTIE = "AUTRE_SORTIE", "Autre Sortie"

    class SensMouvement(models.TextChoices):
        ENTREE = "ENTREE", "Entrée de caisse (+)"
        SORTIE = "SORTIE", "Sortie de caisse (-)"

    # Lien obligatoire avec le Cycle en cours
    cycle = models.ForeignKey(
        Cycle,
        on_delete=models.CASCADE,
        related_name="transactions_caisse",
        verbose_name="Cycle concerné"
    )
    
    adhesion = models.ForeignKey( 
        Adhesion, 
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transactions",
        verbose_name="Membre concerné"
    ) 
    
    cotisation = models.ForeignKey( 
        'cotisations.Cotisation', 
        null=True, blank=True, 
        on_delete=models.SET_NULL,
        related_name="transactions"
    ) 
    pret = models.ForeignKey( 
        'credits.Pret', 
        null=True, blank=True, 
        on_delete=models.SET_NULL,
        related_name="transactions"
    ) 
    remboursement = models.ForeignKey( 
        'credits.Remboursement', 
        null=True, blank=True, 
        on_delete=models.SET_NULL,
        related_name="transactions"
    )
    
    type_transaction = models.CharField( 
        max_length=30, 
        choices=TypeTransaction.choices 
    )
    sens = models.CharField(
        max_length=10,
        choices=SensMouvement.choices,
        default=SensMouvement.ENTREE,
        verbose_name="Sens du flux"
    )
    
    montant = models.DecimalField( 
        max_digits=15, 
        decimal_places=2,
        verbose_name="Montant de l'opération"
    ) 
    solde_apres_operation = models.DecimalField( 
        max_digits=15, 
        decimal_places=2,
        verbose_name="Solde de la caisse après opération"
    ) 
    
    libelle = models.CharField(
        max_length=255,
        verbose_name="Description / Libellé"
    ) 
    date_transaction = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date et heure"
    ) 
    
    # Tracé du trésorier responsable de la saisie/validation
    execute_par = models.ForeignKey(
        Adhesion,
        on_delete=models.PROTECT,
        related_name="transactions_executees",
        verbose_name="Enregistré par (Trésorier)",
        null=True, blank=True
    )
    
    class Meta: 
        verbose_name = "Transaction de caisse" 
        verbose_name_plural = "Transactions de caisse" 
        ordering = ['-date_transaction'] # Les opérations les plus récentes en premier

    def __str__(self): 
        signe = "+" if self.sens == self.SensMouvement.ENTREE else "-"
        return f"[{self.cycle.nom}] {self.type_transaction} : {signe}{self.montant} BIF/FBU"
    
    def clean(self):
        # R2 : Bloque l'enregistrement si le cycle n'est pas actif
        if self.cycle and self.cycle.statut != 'ACTIF': # adaptez selon la valeur exacte du statut ACTIF dans Cycle
            raise ValidationError("Impossible d'enregistrer une transaction sur un cycle non actif.")

    def save(self, *args, **kwargs):
        # R8 : Immuabilité — Si la transaction existe déjà en base, on interdit toute modification
        if self.pk:
            raise ValidationError("Une transaction de caisse enregistrée est immuable et ne peut pas être modifiée.")
        self.full_clean()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        # R8 : Immuabilité — Interdiction stricte de suppression
        raise ValidationError("Une transaction de caisse ne peut pas être supprimée de l'historique.")