from django.urls import path
from . import views

app_name = 'tontines'  # <--- Définit le namespace 'tontines'


urlpatterns = [

    path('', views.home, name='home'),
    path( "",views.tontines_list, name="tontines_list"),
    path('liste/', views.tontines_list, name='tontines_list'),
    path('create/', views.tontine_create, name='tontine_create'),
     path(
        "<int:tontine_id>/",
        views.detail_tontine,
        name="detail_tontine"
    ),
    # Routes pour l'ajout de membres depuis le modal :
   path(
        "<int:tontine_id>/ajouter-membre/",
        views.ajouter_membre,
        name="ajouter_membre"
    ),

]