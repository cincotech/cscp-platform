from django import forms

from .models import (
    SeanceCotisation,
    Cotisation
)



from django import forms

from .models import SeanceCotisation


class SeanceCotisationForm(forms.ModelForm):

    class Meta:

        model = SeanceCotisation

        fields = [
            "numero_seance",
            "date_seance"
        ]

        widgets = {

            "date_seance": forms.DateInput(
                attrs={
                    "type": "date",
                    "class": "form-control"
                }
            ),

            "numero_seance": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 1
                }
            )
        }
    
class CotisationForm(forms.ModelForm):


    class Meta:

        model = Cotisation


        fields = [

            "montant_paye"

        ]


        widgets = {


            "montant_paye": forms.NumberInput(

                attrs={

                    "class":"form-control",

                    "step":"0.01"

                }

            )

        }