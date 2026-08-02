from django.db import models

from django.contrib.auth.models import User



class Membre(models.Model):

    class Sexe(models.TextChoices):
        MASCULIN = "M", "Masculin"
        FEMININ = "F", "Féminin"


    utilisateur = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profil"
    )


    telephone = models.CharField(
        max_length=20,
        unique=True
    )


    photo = models.ImageField(
        upload_to="membres/",
        blank=True,
        null=True
    )


    adresse = models.CharField(
        max_length=255,
        blank=True
    )


    date_naissance = models.DateField(
        blank=True,
        null=True
    )


    sexe = models.CharField(
        max_length=1,
        choices=Sexe.choices
    )


    date_creation = models.DateTimeField(
        auto_now_add=True
    )


    class Meta:
        verbose_name = "Membre"
        verbose_name_plural = "Membres"



    def __str__(self):
        return self.utilisateur.get_full_name()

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