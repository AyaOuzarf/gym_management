from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('admin_dashboard/', views.home_dashboard, name='home_dashboard'),
    path('coach_dashboard/', views.home_dashboard, name='home_dashboard'),
    path('client_dashboard/', views.home_dashboard, name='home_dashboard'),
    path('contact/', views.contact, name='contact'),
    
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),

    path('activité/', views.activité, name='activité'),
    path('réservation/', views.réservation, name='réservation'),#reserver cours

    path('dashboard/', views.dashbord, name='dashboard'),
    path('dashboard/seances', views.client_seances, name='mes_seances'),
    path('dashboard/abonnements', views.client_abonnements, name='mes_abonnements'),
    path('dashboard/cours', views.client_cours, name='mes_cours'),
    path('dashboard/profile/<int:client_id>/', views.client_profile, name='client_profile'),
    path('abonnements/', views.abonnements, name='abonnements'),
    path('dashboard/profile/<int:client_id>/update_image/', views.update_profile_image, name='upload_profile_image'),#ouardia
    path('dashboard/profile/<int:client_id>/update_data/', views.update_client_data, name='update_client_data'),#ouardia

    path('stati', views.statistiques_physiques, name='stati'),
    path('update-fitness-info/<int:client_id>/', views.update_fitness_info, name='update_fitness_info'),
    path('objectifs/', views.mes_objectifs, name='mes_objectifs'),
    path('objectifs/<int:id>/atteint/', views.marquer_comme_atteint, name='marquer_comme_atteint'),
    path('abonnement/', views.abonnement, name='abonnement'),#F souuscrir abonnemnt
    path('dashboard/ajouter_objectif', views.ajouter_objectif, name='ajouter_objectif'),
    path('qui_sommes_nous/', views.qui_sommes_nous, name='qui_sommes_nous'),
    path('abonnement/<int:id>/', views.AnnulerAbon,name="AnnulerAbon"),
    path('cours/<int:cours_id>/', views.details_cours, name='details_cours'),
    path('cours/annuler/<int:id_cours>/', views.supprimer_reservation, name='annulercours'),
    path('chatbot/', views.chatbot, name='chatbot'),
    path('chatpage/', views.chatbot_view, name='chatpage'),
    path("notifications/<int:notification_id>/", views.voir_notification, name="voir_notification"),
    


]


