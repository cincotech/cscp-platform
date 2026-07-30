"""
URL configuration for cscp project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.http import HttpResponse
from django.urls import path, include
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib.auth import views as auth_views
from tontines.views import  detail_tontine, register  # Adaptez l'import selon l'emplacement de votre vue register
from tontines import views as tontines_views


@login_required
def home_view(request):
       return render(request, "home.html")

urlpatterns = [
    
    path('admin/', admin.site.urls),
    path('', tontines_views.home_view, name='home_view'), 
    path('register/', tontines_views.register, name='register'),
    
    path('login/', auth_views.LoginView.as_view(
        redirect_authenticated_user=True
    ), name='login'), # Django cherche automatiquement 'registration/login.html'
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    path('tontines/', include('tontines.urls', namespace='tontines')),
    
]
