from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class Utilisateur(AbstractUser):
    telephone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Numéro de téléphone"
    )
    photo = models.ImageField(
        upload_to="photos_profils/",
        blank=True,
        null=True,
        verbose_name="Photo de profil"
    )
    adresse = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Adresse résidentielle"
    )

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"

    def __str__(self):
        full_name = self.get_full_name()
        return full_name if full_name else self.username


class Membre(models.Model): 
    class Sexe(models.TextChoices): 
        HOMME = "H", "Homme" 
        FEMME = "F", "Femme" 

    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name="profil_membre"  # Facilite l'accès via user.profil_membre
    ) 
    date_naissance = models.DateField(
        blank=True, 
        null=True,
        verbose_name="Date de naissance"
    ) 
    sexe = models.CharField(
        max_length=1, 
        choices=Sexe.choices,
        default=Sexe.HOMME,
        verbose_name="Sexe"
    ) 
    
    class Meta:
        verbose_name = "Profil Membre"
        verbose_name_plural = "Profils Membres"

    def __str__(self): 
        nom_complet = self.utilisateur.get_full_name()
        if nom_complet:
            return nom_complet
        return f"Membre: {self.utilisateur.username}"


class Role(models.Model):
    class CodeRole(models.TextChoices):
        GESTIONNAIRE = "GESTIONNAIRE", "Gestionnaire"
        TRESORIER = "TRESORIER", "Trésorier"
        COMMISSAIRE = "COMMISSAIRE", "Commissaire aux comptes"
        MEMBRE_SIMPLE = "MEMBRE", "Membre simple"

    code = models.CharField(
        max_length=20, 
        choices=CodeRole.choices, 
        unique=True,
        null=True, blank=True,
        verbose_name="Code système"
    )
    libelle = models.CharField(max_length=50, unique=True, verbose_name="Libellé du rôle")
    description = models.TextField(blank=True, verbose_name="Description des responsabilités")

    class Meta:
        verbose_name = "Rôle"
        verbose_name_plural = "Rôles"

    def __str__(self):
        return self.libelle