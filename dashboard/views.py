from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.template import context
from tontines.models import Tontine
from accounts.models import Membre
from cotisations.models import Cotisation
from credits.models import Pret, DemandePret, VoteCredit, Remboursement
from adhesions.models import Adhesion

@login_required
def index(request):

    return render(
        request,
        "dashboard/index.html"
    )

@login_required
def dashboard(request):
    
    context = {
        "nb_tontines": Tontine.objects.count(),
        "nb_membres": Membre.objects.count(),
        "nb_cotisations": Cotisation.objects.count(),
        "nb_credits": Pret.objects.count(),
    }
    return render(request, "dashboard/index.html",context )

def home(request):

    context = {

        "nombre_tontines": Tontine.objects.count(),

        "nombre_membres": Adhesion.objects.count(),

        "nombre_villes":
            Tontine.objects.values(
                "ville"
            ).distinct().count(),

        "tontines_actives":
            Tontine.objects.filter(
                statut="ACTIVE"
            ).count(),

    }

    return render( request,"home.html",context)