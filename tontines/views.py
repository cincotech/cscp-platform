from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.db import transaction
from django.db.models import Q, Sum
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.template import response

from adhesions.models import Adhesion
from cotisations.models import Cotisation
from accounts.models import Utilisateur
from cycles.models import AffectationRole, Cycle, EngagementMembreCycle

User = get_user_model()

from .models import Tontine
from .forms import TontineForm
from .forms import AddMembreForm
from accounts.models import Membre
from credits.models import Pret


def home_view(request):
    user_has_tontines = False

    if request.user.is_authenticated:
        # On vérifie si l'utilisateur est soit gestionnaire, soit membre d'au moins une tontine
        user_has_tontines = Tontine.objects.filter(
            Q(gestionnaire=request.user)
            | Q(adhesions__membre__utilisateur=request.user)
        ).exists()

    stats = {
        'total_tontines': Tontine.objects.count(),
        'total_memberships': Adhesion.objects.count(),
        'total_cotisations_count': Cotisation.objects.count(),
        'total_cotisations_amount': (
            Cotisation.objects.aggregate(Sum('montant'))['montant__sum'] or 0
        ),
        'total_credits_count': Pret.objects.count(),
        'total_credits_amount': (
            Pret.objects.aggregate(Sum('montant_capital'))[
                'montant_capital__sum'
            ]
            or 0
        ),
        'total_villes': (
            Tontine.objects.values('ville')
            .exclude(ville__isnull=True)
            .exclude(ville__exact='')
            .distinct()
            .count()
        ),
        'user_has_tontines': user_has_tontines,  # Booléen pour conditionner le menu
    }

    return render(request, 'home.html', {'stats': stats})

@login_required
def tontine_create(request):
    if request.method == 'POST':
        form = TontineForm(request.POST)
        if form.is_valid():
            # 1. Sauvegarder la tontine
            tontine = form.save(commit=False)
            tontine.gestionnaire = request.user
            tontine.save()
            
            # 2. Récupérer les membres sélectionnés dans le formulaire
            # (Remplace 'membres' par le nom exact du champ dans ton TontineForm)
            membres_selectionnes = form.cleaned_data.get('membres', [])
            
            # 3. Créer les entrées dans la table de jonction Adhesion
            # ❌ Ne pas faire : tontine.membres.add(...)
            # ✅ Faire ceci :
            for membre in membres_selectionnes:
                Adhesion.objects.get_or_create(
                    tontine=tontine,
                    membre=membre,
                    defaults={'statut': 'VALIDE'}  # Ajuste les champs par défaut de ton modèle Adhesion si nécessaire
                )
                
            return redirect('tontines:detail_tontine', pk=tontine.pk) # Redirection vers la vue souhaitée
    else:
        form = TontineForm()
        
    return render(request, 'tontines/create.html', {'form': form})

from accounts.forms import InscriptionForm, NouveauMembreCompletForm

def register(request):
    if request.user.is_authenticated:
        return redirect('home_view')

    if request.method == 'POST':
        # ⚠️ On utilise InscriptionForm au lieu de UserCreationForm !
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Connexion automatique après inscription
            messages.success(request, f"Bienvenue {user.username}, votre compte a été créé !")
            return redirect('home_view')
    else:
        form = InscriptionForm()

    return render(request, 'registration/register.html', {'form': form})


@login_required
def tontines_list(request):
    # 1. Vos tontines (gestionnaire ou membre)
    tontines = (
        Tontine.objects.filter(
            Q(gestionnaire=request.user)
            | Q(adhesions__membre__utilisateur=request.user)
        )
        .distinct()
    )

    # 2. Récupérer tous les utilisateurs enregistrés pour le choix dans le modal
    utilisateurs_existants = Utilisateur.objects.all().order_by(
        'first_name', 'username'
    )

    return render(
        request,
        'tontines/liste.html',
        {
            'tontines': tontines,
            'utilisateurs_existants': utilisateurs_existants,
        },
    )


@login_required
def ajouter_membre_existant(request, tontine_id):
    """Cas 1 : L'utilisateur existe déjà sur la plateforme"""
    tontine = get_object_or_404(Tontine, id=tontine_id)

    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        user = get_object_or_404(Utilisateur, id=user_id)

        # 1. S'assurer qu'il a un profil Membre (le créer si absent)
        membre, _ = Membre.objects.get_or_create(utilisateur=user)

        # 2. Vérifier si l'adhésion existe déjà
        if Adhesion.objects.filter(tontine=tontine, membre=membre).exists():
            messages.warning(
                request,
                f"{user.get_full_name() or user.username} fait déjà partie de cette tontine.",
            )
        else:
            Adhesion.objects.create(
                tontine=tontine, membre=membre, statut=Adhesion.Statut.ACTIVE
            )
            messages.success(
                request,
                f"{user.get_full_name() or user.username} a été ajouté à la tontine !",
            )

    return redirect('tontines:tontines_list')


@login_required
def creer_et_ajouter_membre(request, tontine_id):
    """Cas 2 : L'utilisateur n'existe pas encore"""
    tontine = get_object_or_404(Tontine, id=tontine_id)

    if request.method == 'POST':
        username = request.POST.get('username').strip()
        first_name = request.POST.get('first_name').strip()
        last_name = request.POST.get('last_name').strip()
        email = request.POST.get('email', '').strip()  # <-- Ajout de l'email
        telephone = request.POST.get('telephone').strip()

        # Vérification si l'identifiant est déjà pris
        if Utilisateur.objects.filter(username=username).exists():
            messages.error(
                request,
                f"L'identifiant '{username}' existe déjà. Choisissez-le dans l'onglet 'Compte existant'.",
            )
            return redirect('tontines:detail_tontine', tontine_id=tontine.id)

        # 1. Création du compte Utilisateur avec l'email
        user = Utilisateur.objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,  # <-- Transmis à Django
            telephone=telephone,
            password='Password123!',
        )

        # 2. Création automatique du profil Membre
        membre = Membre.objects.create(utilisateur=user)

        # 3. Création de l'Adhésion
        Adhesion.objects.create(
            tontine=tontine, membre=membre, statut=Adhesion.Statut.ACTIVE
        )

        messages.success(
            request,
            f"Nouveau compte créé ! {user.get_full_name()} a été ajouté à la tontine.",
        )

    return redirect('tontines:detail_tontine', tontine_id=tontine.id)


@login_required
def detail_tontine(request, tontine_id):
    tontine = get_object_or_404(Tontine, id=tontine_id)

    # 1. Récupérer le cycle actuellement en cours
    cycle_actif = Cycle.objects.filter(
        tontine=tontine, statut=Cycle.StatutCycle.EN_COURS
    ).first()

    # 2. Récupérer les membres adhérents
    adhesions = Adhesion.objects.filter(
        tontine=tontine, 
        statut=Adhesion.Statut.ACTIVE
    ).select_related('membre__utilisateur')

    # 3. Récupérer les rôles et engagements du cycle actif s'il existe
    roles_membres = {}
    engagements_membres = {}

    if cycle_actif:
        # Map: membre_id -> Objet AffectationRole
        affectations = AffectationRole.objects.filter(
            cycle=cycle_actif
        ).select_related('role')
        roles_membres = {aff.membre_id: aff.role for aff in affectations}

        # Map: membre_id -> Objet EngagementMembreCycle
        engagements = EngagementMembreCycle.objects.filter(cycle=cycle_actif)
        engagements_membres = {eng.membre_id: eng for eng in engagements}

    # Structurer la liste pour le template
    membres_details = []
    for adh in adhesions:
        membres_details.append(
            {
                'adhesion': adh,
                'membre': adh.membre,
                'role': roles_membres.get(adh.membre.id),
                'engagement': engagements_membres.get(adh.membre.id),
            }
        )

    context = {
        'tontine': tontine,
        'cycle_actif': cycle_actif,
        'membres_details': membres_details,
    }
    print("Membres reçus :", membres_details)
    return render(request, 'tontines/detail.html', context)
