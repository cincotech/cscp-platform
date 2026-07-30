from django import forms
from django.contrib.auth import get_user_model  # <--- 1. Importer get_user_model
from django.contrib.auth.forms import UserCreationForm
from .models import Membre

User = get_user_model()  # <--- 2. Récupérer le modèle utilisateur actif (Utilisateur)

class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'adresse@exemple.com', 'class': 'form-control'})
    )
    first_name = forms.CharField(
        max_length=30,
        required=True,
        label="Prénom",
        widget=forms.TextInput(attrs={'placeholder': 'Ex: Jean', 'class': 'form-control'})
    )
    last_name = forms.CharField(
        max_length=30,
        required=True,
        label="Nom",
        widget=forms.TextInput(attrs={'placeholder': 'Ex: Nkurunziza', 'class': 'form-control'})
    )

    class Meta(UserCreationForm.Meta):
        model = User  # <--- 3. Utiliser le modèle personnalisé ici
        fields = ['username', 'first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Application automatique des classes Bootstrap sur les champs par défaut
        for field in self.fields.values():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'

InscriptionForm = RegisterForm

from django import forms
from django.contrib.auth import get_user_model
from .models import Membre

Utilisateur = get_user_model()

class NouveauMembreCompletForm(forms.ModelForm):
    # Champs issus d'Utilisateur
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'exemple@email.com'})
    )
    adresse = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Quartier, Avenue...'})
    )
    photo = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control'})
    )

    # Champs issus de Membre
    date_naissance = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    sexe = forms.ChoiceField(
        choices=Membre.Sexe.choices,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = Utilisateur
        fields = ['username', 'first_name', 'last_name', 'telephone', 'email', 'adresse', 'photo']