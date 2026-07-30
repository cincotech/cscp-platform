from django.urls import path
from . import views
from cycles.views import ouvrir_cycle

app_name = 'tontines'  # <--- Définit le namespace 'tontines'


urlpatterns = [

    path('', views.home_view, name='home_view'),
    path( "",views.tontines_list, name="tontines_list"),
    path('liste/', views.tontines_list, name='tontines_list'),
    path('create/', views.tontine_create, name='tontine_create'),
    path('<int:tontine_id>/', views.detail_tontine, name='detail_tontine'),
    
    # Routes pour l'ajout de membres depuis le modal :
    path('<int:tontine_id>/ajouter-existant/', views.ajouter_membre_existant, name='ajouter_membre_existant'),
    path('<int:tontine_id>/creer-membre/', views.creer_et_ajouter_membre, name='creer_et_ajouter_membre'),
    
    path(
        '<int:tontine_id>/ouvrir-cycle/',
        ouvrir_cycle,
        name='ouvrir_cycle',
    ),

]