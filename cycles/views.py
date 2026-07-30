from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from tontines.models import Tontine

from .models import Cycle


@login_required
def ouvrir_cycle(request, tontine_id):
    tontine = get_object_or_404(Tontine, id=tontine_id)

    # Sécurité : Seul le gestionnaire de la tontine peut ouvrir un cycle
    if request.user != tontine.gestionnaire:
        messages.error(
            request, 'Action non autorisée. Seul le gestionnaire peut exécuter cette action.'
        )
        return redirect('tontines:detail_tontine', tontine_id=tontine.id)

    if request.method == 'POST':
        date_debut = request.POST.get('date_debut')
        date_fin_prevue = request.POST.get('date_fin_prevue')
        nom = request.POST.get('nom')
        valeur_part = request.POST.get('valeur_part', 5000)
        taux_interet = request.POST.get('taux_interet_pret', 5.0)

        # Vérifier si un cycle est déjà actif
        if Cycle.objects.filter(
            tontine=tontine, statut=Cycle.StatutCycle.EN_COURS
        ).exists():
            messages.error(
                request,
                'Un cycle est déjà en cours. Veuillez le clôturer avant d’en ouvrir un autre.',
            )
            return redirect('tontines:detail_tontine', tontine_id=tontine.id)

        dernier_cycle = (
            Cycle.objects.filter(tontine=tontine)
            .order_by('-numero_cycle')
            .first()
        )
        prochain_numero = (
            (dernier_cycle.numero_cycle + 1) if dernier_cycle else 1
        )

        Cycle.objects.create(
            tontine=tontine,
            numero_cycle=prochain_numero,
            nom=nom or f'Cycle {prochain_numero}',
            date_debut=date_debut,
            date_fin_prevue=date_fin_prevue,
            valeur_part=valeur_part,
            taux_interet_pret=taux_interet,
            statut=Cycle.StatutCycle.EN_COURS,
        )

        messages.success(
            request, f'Le cycle {prochain_numero} a été ouvert avec succès !'
        )

    return redirect('tontines:detail_tontine', tontine_id=tontine.id)