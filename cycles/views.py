from itertools import cycle
from django.contrib import messages
from django.http import request
from django.utils import timezone
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib.auth.decorators import login_required
from django.db import transaction


from accounts.models import Membre
from tontines.models import Tontine
from adhesions.models import Adhesion

from .forms import CycleForm

from .models import (
    Cycle,
    EngagementMembreCycle,
    AffectationRole
)

@login_required
def create_cycle(request, tontine_id):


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
            "tontines:detail_tontine",
            tontine.id
        )



    if request.method == "POST":


        form = CycleForm(
            request.POST
        )


        if form.is_valid():


            cycle = form.save(
                commit=False
            )


            cycle.tontine = tontine


            cycle.save()



            return redirect(

                "tontines:detail_tontine",

                tontine.id

            )



    else:


        # proposer automatiquement le prochain numéro

        dernier_cycle = Cycle.objects.filter(

            tontine=tontine

        ).order_by(

            "-numero_cycle"

        ).first()



        prochain_numero = 1


        if dernier_cycle:

            prochain_numero = (
                dernier_cycle.numero_cycle + 1
            )



        form = CycleForm(
            initial={
                "numero_cycle": prochain_numero
            }
        )




    return render(

        request,

        "cycles/create.html",

        {
            "form":form,
            "tontine":tontine
        }

    )
    
@login_required
def configure_cycle(request, cycle_id):

    cycle = get_object_or_404(
        Cycle,
        id=cycle_id
    )

    tontine = cycle.tontine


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
            "tontines:detail_tontine",
            tontine.id
        )


    membres = Membre.objects.filter(
        adhesions__tontine=tontine,
        adhesions__statut=Adhesion.Statut.ACTIVE
    ).distinct()



    if request.method == "POST":

        with transaction.atomic():

            for membre in membres:

                nombre_parts = request.POST.get(
                    f"membre_{membre.id}"
                )


                if nombre_parts:

                    nombre_parts = int(nombre_parts)


                    if nombre_parts > 0:

                        EngagementMembreCycle.objects.update_or_create(

                            cycle=cycle,

                            membre=membre,

                            defaults={
                                "nombre_parts": nombre_parts,
                                "montant_fixe_engagement":
                                    nombre_parts * cycle.valeur_part
                            }

                        )


        return redirect(
            "tontines:detail_tontine",
            tontine.id
        )



    engagements = {
        e.membre.id: e.nombre_parts
        for e in cycle.engagements.all()
    }


    return render(
        request,
        "cycles/configure.html",
        {
            "cycle": cycle,
            "membres": membres,
            "engagements": engagements
        }
    )
    
@login_required
def configure_roles(request, cycle_id):

    cycle = get_object_or_404(Cycle, pk=cycle_id)

    # seul le président peut attribuer les rôles
    est_president = Adhesion.objects.filter(
        tontine=cycle.tontine,
        membre=request.user.profil,
        role=Adhesion.Role.PRESIDENT,
        statut=Adhesion.Statut.ACTIVE,
    ).exists()

    if not est_president:
        return redirect("tontines:detail_tontine", cycle.tontine.id)

    membres = Membre.objects.filter(
        adhesions__tontine=cycle.tontine,
        adhesions__statut=Adhesion.Statut.ACTIVE
    ).distinct()

    if request.method == "POST":

        AffectationRole.objects.filter(
            cycle=cycle
        ).delete()

        for membre in membres:

            role = request.POST.get(f"role_{membre.id}")

            if role:

                AffectationRole.objects.create(
                    cycle=cycle,
                    membre=membre,
                    role=role
                )

        return redirect(
            "tontines:detail_tontine",
            cycle.tontine.id
        )

    affectations = {
        a.membre.id: a.role
        for a in AffectationRole.objects.filter(cycle=cycle)
    }

    # valeur utilisée directement dans le template
    for membre in membres:
        membre.role_cycle = affectations.get(membre.id, "")

    return render(
        request,
        "cycles/roles.html",
        {
            "cycle": cycle,
            "membres": membres,
            "roles": AffectationRole.RoleCycle.choices,
        },
    )

@login_required
def valider_cycle(request, cycle_id):

    cycle = get_object_or_404(
        Cycle,
        id=cycle_id
    )

    if cycle.valide:
        messages.warning(
            request,
            "Cycle déjà validé."
        )

        return redirect(
            "tontines:detail_tontine",
            cycle.tontine.id
        )

    nb_membres = cycle.engagements.count()

    if nb_membres == 0:

        messages.error(
            request,
            "Aucun engagement."
        )

        return redirect(
            "cycles:configure_cycle",
            cycle.id
        )

    president = cycle.affectations_roles.filter(
        role=AffectationRole.RoleCycle.PRESIDENT
    ).exists()

    if not president:

        messages.error(
            request,
            "Aucun président."
        )

        return redirect(
            "cycles:configure_roles",
            cycle.id
        )

    caissier = cycle.affectations_roles.filter(
        role=AffectationRole.RoleCycle.CAISSIER
    ).exists()

    if not caissier:

        messages.error(
            request,
            "Aucun caissier."
        )

        return redirect(
            "cycles:configure_roles",
            cycle.id
        )

    cycle.valide = True
    cycle.date_validation = timezone.now()

    cycle.save()

    messages.success(
        request,
        "Cycle validé avec succès."
    )

    return redirect(
        "tontines:detail_tontine",
        cycle.tontine.id
    )
    
@login_required
def demarrer_cycle(request, cycle_id):

    cycle = get_object_or_404(
        Cycle,
        id=cycle_id
    )

    if not cycle.valide:

        messages.error(
            request,
            "Le cycle doit être validé."
        )

        return redirect(
            "tontines:detail_tontine",
            cycle.tontine.id
        )

    cycle.statut = Cycle.StatutCycle.EN_COURS

    cycle.date_demarrage = timezone.now()

    cycle.save()

    messages.success(
        request,
        "Le cycle est maintenant en cours."
    )

    return redirect(
        "tontines:detail_tontine",
        cycle.tontine.id
    )