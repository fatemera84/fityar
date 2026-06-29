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
    path("my-athletes/",views.my_athletes,name="my_athletes"),
    path("athlete/<int:athlete_id>/",views.athlete_detail,name="athlete_detail"),
    path("athlete/<int:athlete_id>/create-program/",views.create_training_program,name="create_training_program"),
    path("my-programs/",views.my_training_programs,name="my_training_programs"),
    path("athlete/<int:athlete_id>/create-diet/",views.create_diet_plan,name="create_diet_plan"),
    path("my-diet-plans/",views.my_diet_plans,name="my_diet_plans"),
    path("my-coach/",views.my_coach,name="my_coach"),
    path("chat/<int:user_id>/",views.chat_view,name="chat"),
    path("progress/",views.my_progress_reports, name="my_progress_reports"),
    path("training-program/<int:program_id>/edit/",views.edit_training_program,name="edit_training_program"),
    path("training-program/<int:program_id>/delete/",views.delete_training_program, name="delete_training_program"),
    path("diet-plan/<int:plan_id>/edit/",views.edit_diet_plan,name="edit_diet_plan"),
    path("diet-plan/<int:plan_id>/delete/",views.delete_diet_plan,name="delete_diet_plan"),
    path("notifications/",views.notifications,name="notifications"),
    path("notification/<int:notification_id>/read/",views.mark_notification_read,name="mark_notification_read"),
    path("verify-email/",views.verify_email,name="verify_email"),
    path("tickets/",views.my_tickets,name="my_tickets"),
    path("admin/tickets/",views.manage_tickets,name="manage_tickets"),
    path("manage-tickets/",views.manage_tickets,name="manage_tickets"),
    path("posts/create/",views.create_post,name="create_post"),
    path("posts/manage/",views.manage_posts,name="manage_posts"),
    path("posts/<int:post_id>/edit/",views.edit_post,name="edit_post"),
    path("posts/<int:post_id>/delete/",views.delete_post, name="delete_post"),
    path("posts/<int:post_id>/",views.post_detail,name="post_detail"),
    path("aboutUS/" , views.about , name = "aboutus"),
    ]

