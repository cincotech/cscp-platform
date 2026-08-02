from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db.models import Q, Sum
from django.contrib import messages

from adhesions.models import Adhesion
from cotisations.models import Cotisation
from cycles.models import AffectationRole, Cycle, EngagementMembreCycle
from credits.models import Pret

from .models import Tontine
from .forms import TontineForm

from accounts.models import Membre


User = get_user_model()

def home(request):

    user_has_tontines = False


    if request.user.is_authenticated:

        # Un utilisateur possède une tontine s'il est membre actif
        # d'au moins une tontine
        user_has_tontines = Tontine.objects.filter(
            adhesions__membre__utilisateur=request.user,
            adhesions__statut=Adhesion.Statut.ACTIVE
        ).exists()



    stats = {

        # Nombre total de tontines
        "total_tontines":
            Tontine.objects.count(),


        # Nombre total d'adhésions actives
        "total_memberships":
            Adhesion.objects.filter(
                statut=Adhesion.Statut.ACTIVE
            ).count(),


        # Nombre de cotisations
        "total_cotisations_count":
            Cotisation.objects.count(),


        # Montant total des cotisations
        "total_cotisations_amount":
            Cotisation.objects.aggregate(
                total=Sum("montant_paye")
            )["total"] or 0,



        # Nombre de crédits accordés
        "total_credits_count":
            Pret.objects.count(),



        # Montant total des crédits
        "total_credits_amount":
            Pret.objects.aggregate(
                total=Sum("montant_capital")
            )["total"] or 0,



        # Nombre de villes couvertes
        "total_villes":
            Tontine.objects
            .exclude(ville="")
            .values("ville")
            .distinct()
            .count(),



        # Indique si l'utilisateur connecté appartient à une tontine
        "user_has_tontines":
            user_has_tontines
    }



    return render(
        request,
        "home.html",
        {
            "stats": stats
        }
    )


@login_required
def tontine_create(request):

    if request.method == "POST":

        form = TontineForm(request.POST)

        if form.is_valid():

            # Ne sauvegarde pas encore en base
            tontine = form.save(commit=False)

            # Récupérer le membre connecté
            membre = request.user.profil

            # Affecter le créateur
            tontine.createur = membre

            # Maintenant sauvegarder
            tontine.save()


            # Ajouter automatiquement le créateur comme président
            Adhesion.objects.create(
                tontine=tontine,
                membre=membre,
                role=Adhesion.Role.PRESIDENT,
                statut=Adhesion.Statut.ACTIVE
            )


            return redirect(
                "tontines:tontines_list"
            )

    else:
        form = TontineForm()


    return render(
        request,
        "tontines/create.html",
        {
            "form": form
        }
    )

User = get_user_model()


@login_required
def tontines_list(request):

    tontines = Tontine.objects.filter(
        adhesions__membre__utilisateur=request.user,
        adhesions__statut="ACTIVE"
    ).distinct()


    return render(
        request,
        "tontines/liste.html",
        {
            "tontines": tontines
        }
    )

@login_required
def detail_tontine(request, tontine_id):

    tontine = get_object_or_404(
        Tontine,
        id=tontine_id
    )


    adhesions = Adhesion.objects.filter(
        tontine=tontine,
        statut=Adhesion.Statut.ACTIVE
    ).select_related(
        "membre__utilisateur"
    )
    
    cycles = Cycle.objects.filter(
        tontine=tontine
    ).order_by(
        "-numero_cycle"
    )
    
    est_responsable = Adhesion.objects.filter(

        tontine=tontine,

        membre=request.user.profil,

        role__in=[
            Adhesion.Role.PRESIDENT,
            Adhesion.Role.ADMINISTRATEUR
        ],

        statut=Adhesion.Statut.ACTIVE

    ).exists()



    return render(
        request,
        "tontines/detail.html",
        {
            "tontine": tontine,
            "cycles":cycles,
            "adhesions": adhesions,
            "est_responsable": est_responsable
        }
    )
    

@login_required
def ajouter_membre(request, tontine_id):

    tontine = get_object_or_404(
        Tontine,
        id=tontine_id
    )


    # Vérifier que l'utilisateur est responsable

    est_responsable = Adhesion.objects.filter(
        tontine=tontine,
        membre=request.user.profil,
        role__in=[
            Adhesion.Role.PRESIDENT,
            Adhesion.Role.ADMINISTRATEUR
        ],
        statut=Adhesion.Statut.ACTIVE
    ).exists()


    if not est_responsable:
        return redirect(
            "tontines:tontines_list"
        )



    if request.method == "POST":


        user_id = request.POST.get(
            "user_id"
        )


        utilisateur = get_object_or_404(
            User,
            id=user_id
        )


        membre = get_object_or_404(
            Membre,
            utilisateur=utilisateur
        )



        Adhesion.objects.create(

            tontine=tontine,

            membre=membre,

            role=Adhesion.Role.MEMBRE,

            statut=Adhesion.Statut.ACTIVE

        )


        return redirect(
            "tontines:detail_tontine",
            tontine.id
        )



    membres_disponibles = Membre.objects.exclude(

        id__in=Adhesion.objects.filter(
            tontine=tontine
        ).values(
            "membre_id"
        )

    )



    return render(

        request,

        "tontines/ajouter_membre.html",

        {
            "tontine":tontine,
            "membres":membres_disponibles
        }

    )
    
@login_required
def creer_et_ajouter_membre(request,tontine_id):

    tontine=get_object_or_404(
        Tontine,
        id=tontine_id
    )


    if request.method=="POST":


        user=User.objects.create_user(
            username=request.POST["username"],
            first_name=request.POST["first_name"],
            last_name=request.POST["last_name"],
            email=request.POST["email"],
            password="Password123!"
        )


        membre=Membre.objects.create(
            utilisateur=user,
            telephone=request.POST["telephone"]
        )


        Adhesion.objects.create(
            tontine=tontine,
            membre=membre,
            role="MEMBRE"
        )


        messages.success(
            request,
            "Nouveau membre créé"
        )


    return redirect(
        "tontines:detail_tontine",
        tontine.id
    )