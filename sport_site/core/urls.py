# core/urls.py

from django.urls import path
from . import views 


urlpatterns = [
    path('', views.home, name='home'), 
    path('register/', views.register, name='register'),
    path("login/", views.user_login, name="login"),
    path('logout/', views.user_logout, name="logout"),
    path("athlete/profile/edit/", views.athlete_profile_edit, name="athlete_profile_edit"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("coaches/", views.coach_list, name="coach_list"),
    path("subscriptions/",views.subscription_plans,name="subscription_plans"),
    path("coach/profile/edit/",views.coach_profile_edit,name="coach_profile_edit"),
    path("coaches/", views.coach_list, name="coach_list"),
    path("coach/<int:coach_id>/",views.coach_detail, name="coach_detail"),
    path("coach/<int:coach_id>/reserve/",views.reserve_coach,name="reserve_coach"),
    path("my-reservations/",views.my_reservations,name="my_reservations"),
    path("reservation/<int:reservation_id>/pay/",views.pay_reservation,name="pay_reservation"),
    path("coach/<int:coach_id>/review/",views.add_review,name="add_review"),
]

