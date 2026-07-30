from django import forms
from django.contrib.auth.models import User
from django.contrib.auth import get_user_model  # <-- On importe get_user_model
from .models import Tontine


# Récupère le modèle utilisateur actif (dans votre cas 'accounts.Utilisateur')
User = get_user_model()

class AddMembreForm(forms.Form):
    membre = forms.ModelChoiceField(
        queryset=User.objects.all(),
        label="Sélectionner un membre",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    
class TontineForm(forms.ModelForm):
    class Meta:
        model = Tontine
        fields = ['nom', 'code_tontine', 'ville', 'description', 'statut']
        labels = {
            'nom': 'Nom de la tontine',
            'code_tontine': 'Code unique',
            'ville': 'Ville / Localité',
            'description': 'Description (optionnel)',
            'statut': 'Statut initial',
        }
