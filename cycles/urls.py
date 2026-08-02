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

]