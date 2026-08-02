from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as django_logout
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required

from .forms import RegisterForm


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            
            # login(request, user)
             # Connexion automatique après inscription
            auth_login(request, user)
            messages.success(
                request,
                "Votre compte a été créé avec succès."
            )
            return redirect("tontines:tontine_create")
    else:
        form = RegisterForm()
    return render(
        request,
        "registration/register.html",
        {"form": form}
    )
    
def user_login(request):

    if request.user.is_authenticated:
        return redirect("home")


    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")


        user = authenticate(
            request,
            username=username,
            password=password
        )


        if user is not None:

            auth_login(request, user)

            messages.success(
                request,
                f"Bienvenue {user.get_full_name() or user.username} !"
            )

            return redirect("home")


        else:

            messages.error(
                request,
                "Nom d'utilisateur ou mot de passe incorrect."
            )


    return render(
        request,
        "registration/login.html"
    )



@login_required
def user_logout(request):
    django_logout(request)
    return redirect("home")