from urllib import request
import uuid
from django.db.models import Sum, Count
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from collections import defaultdict

import cotisations
from cycles.models import (
    Cycle,
    AffectationRole,
    EngagementMembreCycle
)

from .models import (
    Cotisation,
    SeanceCotisation,
     Recu
)

from .forms import (
    CotisationForm,
    SeanceCotisationForm
)


# ======================================================
# Vérifier que l'utilisateur est caissier du cycle
# ======================================================

def est_caissier(user, cycle):

    if not hasattr(user, "profil"):
        return False


    return AffectationRole.objects.filter(

        cycle=cycle,

        membre=user.profil,

        role=AffectationRole.RoleCycle.CAISSIER

    ).exists()



# ======================================================
# Liste des cotisations d'un cycle
# ======================================================
from collections import OrderedDict

@login_required
def liste_cotisations(request, cycle_id):

    cycle = get_object_or_404(
        Cycle,
        id=cycle_id
    )

    if not est_membre_actif_cycle(request.user, cycle):
        messages.error(
            request,
            "Vous n'êtes pas membre actif de cette tontine."
        )
        return redirect("dashboard")

    cotisations = (
        Cotisation.objects.filter(
            seance__cycle=cycle
        )
        .select_related(
            "membre",
            "membre__utilisateur",
            "seance"
        )
        .order_by(
            "seance__numero_seance",
            "membre__utilisateur__first_name"
        )
    )

    seances_cotisations = OrderedDict()

    for cotisation in cotisations:

        if cotisation.seance not in seances_cotisations:
            seances_cotisations[cotisation.seance] = []

        seances_cotisations[cotisation.seance].append(
            cotisation
        )

    return render(
        request,
        "cotisations/liste.html",
        {
            "cycle": cycle,
            "seances_cotisations": seances_cotisations.items(),
        },
    )        
    
# ======================================================
# Création d'une séance de cotisation
# ======================================================
@login_required
def creer_seance(request, cycle_id):

    cycle = get_object_or_404(
        Cycle,
        id=cycle_id
    )


    if not est_caissier(request.user, cycle):

        messages.error(
            request,
            "Vous n'êtes pas le caissier du cycle."
        )

        return redirect(
            "tontines:detail_tontine",
            cycle.tontine.id
        )


    if request.method == "POST":

        form = SeanceCotisationForm(request.POST)


        if form.is_valid():

            seance = form.save(commit=False)

            seance.cycle = cycle

            seance.save()


            messages.success(
                request,
                "Séance créée avec succès."
            )


            return redirect(
                "cotisations:enregistrer",
                seance.id
            )


    else:

        form = SeanceCotisationForm()


    return render(
        request,
        "cotisations/creer_seance.html",
        {
            "form": form,
            "cycle": cycle
        }
    )
    
# ======================================================
# Enregistrer les cotisations d'une séance
# ======================================================

@login_required
def enregistrer_cotisations(request, seance_id):

    seance = get_object_or_404(
        SeanceCotisation,
        id=seance_id
    )


    cycle = seance.cycle


    if not est_caissier(request.user, cycle):

        messages.error(
            request,
            "Vous n'êtes pas le caissier du cycle."
        )

        return redirect(
            "tontines:detail_tontine",
            cycle.tontine.id
        )


    engagements = EngagementMembreCycle.objects.filter(
    cycle=cycle
).select_related(
    "membre","membre__utilisateur"
)


    if request.method == "POST":

        with transaction.atomic():


            for engagement in engagements:


                champ = (
                    f"membre_{engagement.membre.id}"
                )


                montant = request.POST.get(champ)



                if montant:


                    Cotisation.objects.update_or_create(

                        seance=seance,

                        membre=engagement.membre,

                        defaults={

                            "montant_attendu":
                                engagement.montant_fixe_engagement,

                            "montant_paye":
                                montant,

                            "enregistre_par":
                                request.user.profil
                        }

                    )


        messages.success(
            request,
            "Les cotisations ont été enregistrées."
        )
        
        print("===== COTISATIONS CREEES =====")

        for c in Cotisation.objects.filter(seance=seance):
            print(
                c.membre,
                c.montant_paye,
                c.seance.date_seance
            )

        print("==============================")

        return redirect(
            "cotisations:detail_seance",
            seance.id
        )



    return render(
        request,
        "cotisations/enregistrer.html",
        {
            "seance": seance,
            "cycle": cycle,
            "engagements": engagements
        }
    )



# ======================================================
# Détail d'une séance
# ======================================================

@login_required
def detail_seance(request, seance_id):

    seance = get_object_or_404(
        SeanceCotisation,
        id=seance_id
    )


    cotisations = Cotisation.objects.filter(

        seance=seance

    ).select_related(
        "membre"
    )


    return render(
        request,
        "cotisations/detail_seance.html",
        {
            "seance": seance,
            "cotisations": cotisations
        }
    )



# ======================================================
# Générer reçu
# ======================================================

@login_required
def generer_recu(request, cotisation_id):

    cotisation = get_object_or_404(
        Cotisation,
        id=cotisation_id
    )


    recu = getattr(
        cotisation,
        "recu",
        None
    )


    if not recu:

        recu = Recu.objects.create(
            cotisation=cotisation,
            numero=f"REC-{uuid.uuid4().hex[:8].upper()}"
        )


        messages.success(
            request,
            "Reçu généré avec succès."
        )


    else:

        messages.info(
            request,
            "Ce paiement possède déjà un reçu."
        )



    return render(
        request,
        "cotisations/recu.html",
        {
            "recu": recu,
            "cotisation": cotisation
        }
    )
    
    
# ======================================================
# Vérifier que l'utilisateur est membre actif du cycle
# ======================================================

def est_membre_actif_cycle(user, cycle):

    print("==============================")
    print("USER CONNECTE :", user)
    print("USER ID :", user.id)

    profil = getattr(user, "profil", None)

    print("PROFIL :", profil)

    if profil:
        print("PROFIL ID :", profil.id)


    engagements = EngagementMembreCycle.objects.filter(
        cycle=cycle
    )


    print("ENGAGEMENTS DU CYCLE :")

    for e in engagements:
        print(
            e.membre.id,
            e.membre,
            "USER ID =",
            e.membre.utilisateur.id
        )


    resultat = EngagementMembreCycle.objects.filter(
        cycle=cycle,
        membre=profil
    ).exists()


    print("RESULTAT :", resultat)
    print("==============================")


    return resultat


# ======================================================
# Situation des cotisations du cycle
# Accessible aux membres actifs
# ======================================================

@login_required
def situation_cotisations(request, cycle_id):

    print("==============================")
    print("SITUATION COTISATIONS")
    print("USER :", request.user)
    print("PROFIL :", getattr(request.user, "profil", None))
    print("CYCLE :", cycle_id)
    print("==============================")
    

    cycle = get_object_or_404(
        Cycle,
        id=cycle_id
    )


    # Vérification membre actif
    if not est_membre_actif_cycle(
        request.user,
        cycle
    ):


        messages.error(
            request,
            "Vous n'êtes pas membre actif de cette tontine."
        )


        return redirect(
            "dashboard"
        )



    # Nombre de séances déjà créées
    nombre_seances = SeanceCotisation.objects.filter(
        cycle=cycle
    ).count()



    engagements = EngagementMembreCycle.objects.filter(
        cycle=cycle
    ).select_related(
        "membre",
        "membre__utilisateur"
    )



    membres = []



    for engagement in engagements:


        total_paye = Cotisation.objects.filter(
            membre=engagement.membre,
            seance__cycle=cycle
        ).aggregate(
            total=Sum("montant_paye")
        )["total"] or 0



        # Montant d'une séance
        montant_par_seance = (
            engagement.montant_fixe_engagement
        )



        # Cumul attendu selon les séances
        total_attendu = (
            montant_par_seance *
            nombre_seances
        )



        reste = (
            total_attendu -
            total_paye
        )



        # Statut paiement

        if reste <= 0:

            statut = "À jour"


        elif total_paye > 0:

            statut = "Partiel"


        else:

            statut = "Non payé"



        membres.append({

            "membre": engagement.membre,

            "parts": engagement.nombre_parts,

            "nombre_seances": nombre_seances,

            "montant_par_seance": montant_par_seance,

            "attendu": total_attendu,

            "paye": total_paye,

            "reste": reste,

            "statut": statut

        })



    return render(
        request,
        "cotisations/situation.html",
        {

            "cycle": cycle,

            "nombre_seances": nombre_seances,

            "membres": membres

        }
    )