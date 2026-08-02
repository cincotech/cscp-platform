from django.urls import path

from . import views



app_name="cycles"



urlpatterns=[


    path(

        "create/<int:tontine_id>/",

        views.create_cycle,

        name="create_cycle"

    ),

    path(
        "configure/<int:cycle_id>/",
        views.configure_cycle,
        name="configure_cycle"
    ),
    
    path(
    "roles/<int:cycle_id>/",
    views.configure_roles,
    name="configure_roles",
),
    
    path(
        "validate/<int:cycle_id>/",
        views.valider_cycle,
        name="valider_cycle",
    ),

    path(
        "start/<int:cycle_id>/",
        views.demarrer_cycle,
        name="demarrer_cycle",
    ),

]