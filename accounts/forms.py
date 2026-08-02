from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Membre


class RegisterForm(UserCreationForm):

    first_name = forms.CharField(
        label="Prénom",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Votre prénom"
            }
        )
    )


    last_name = forms.CharField(
        label="Nom",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Votre nom"
            }
        )
    )


    email = forms.EmailField(
        label="Adresse email",
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "exemple@email.com"
            }
        )
    )


    telephone = forms.CharField(
        label="Téléphone",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "+257 ..."
            }
        )
    )


    adresse = forms.CharField(
        label="Adresse",
        required=False,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 2,
                "placeholder": "Ville, quartier..."
            }
        )
    )


    date_naissance = forms.DateField(
        label="Date de naissance",
        required=False,
        widget=forms.DateInput(
            attrs={
                "type": "date",
                "class": "form-control"
            }
        )
    )


    sexe = forms.ChoiceField(
        label="Sexe",
        choices=Membre.Sexe.choices,
        widget=forms.Select(
            attrs={
                "class": "form-select"
            }
        )
    )


    photo = forms.ImageField(
        label="Photo",
        required=False,
        widget=forms.FileInput(
            attrs={
                "class": "form-control"
            }
        )
    )


    class Meta:

        model = User

        fields = [
            "first_name",
            "last_name",
            "email",
            "telephone",
            "adresse",
            "date_naissance",
            "sexe",
            "photo",
            "username",
            "password1",
            "password2",
        ]


    username = forms.CharField(
        label="Nom utilisateur",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Identifiant de connexion"
            }
        )
    )


    password1 = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control"
            }
        )
    )


    password2 = forms.CharField(
        label="Confirmation du mot de passe",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control"
            }
        )
    )


    def save(self, commit=True):

        user = super().save(commit)

        Membre.objects.create(
            utilisateur=user,
            telephone=self.cleaned_data["telephone"],
            adresse=self.cleaned_data["adresse"],
            date_naissance=self.cleaned_data["date_naissance"],
            sexe=self.cleaned_data["sexe"],
            photo=self.cleaned_data.get("photo")
        )

        return user
    

    def clean_email(self):
        email = self.cleaned_data["email"]

        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                "Cette adresse e-mail est déjà utilisée."
            )

        return email

    def clean_telephone(self):
        telephone = self.cleaned_data["telephone"]

        if Membre.objects.filter(telephone=telephone).exists():
            raise forms.ValidationError(
                "Ce numéro de téléphone est déjà utilisé."
            )

        return telephone

    def save(self, commit=True):

        user = super().save(commit=False)

        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.email = self.cleaned_data["email"]

        if commit:
            user.save()

            Membre.objects.create(
                utilisateur=user,
                telephone=self.cleaned_data["telephone"],
                adresse=self.cleaned_data["adresse"],
                date_naissance=self.cleaned_data["date_naissance"],
                sexe=self.cleaned_data["sexe"],
                photo=self.cleaned_data["photo"],
            )

        return user