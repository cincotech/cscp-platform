from django import forms

from .models import Cycle



class CycleForm(forms.ModelForm):

    class Meta:

        model = Cycle

        fields = [
            "numero_cycle",
            "nom",
            "date_debut",
            "date_fin_prevue",
            "valeur_part",
            "taux_interet_pret",
        ]


        widgets = {

            "date_debut": forms.DateInput(
                attrs={
                    "type":"date",
                    "class":"form-control"
                }
            ),


            "date_fin_prevue": forms.DateInput(
                attrs={
                    "type":"date",
                    "class":"form-control"
                }
            ),


            "numero_cycle": forms.NumberInput(
                attrs={
                    "class":"form-control"
                }
            ),


            "nom": forms.TextInput(
                attrs={
                    "class":"form-control"
                }
            ),


            "valeur_part": forms.NumberInput(
                attrs={
                    "class":"form-control"
                }
            ),


            "taux_interet_pret": forms.NumberInput(
                attrs={
                    "class":"form-control"
                }
            ),

        }