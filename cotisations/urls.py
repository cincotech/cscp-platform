from django.urls import path

from . import views


app_name = "cotisations"


urlpatterns = [

    path(
        "cycle/<int:cycle_id>/",
        views.liste_cotisations,
        name="liste_cotisations"
    ),


    path(
        "cycle/<int:cycle_id>/seance/",
        views.creer_seance,
        name="creer_seance"
    ),


    path(
        "seance/<int:seance_id>/enregistrer/",
        views.enregistrer_cotisations,
        name="enregistrer"
    ),


    path(
        "seance/<int:seance_id>/",
        views.detail_seance,
        name="detail_seance"
    ),


   path(
    "recu/<int:cotisation_id>/",
    views.generer_recu,
    name="recu"
),
    path(
    "cycle/<int:cycle_id>/situation/",
    views.situation_cotisations,
    name="situation"
),
]