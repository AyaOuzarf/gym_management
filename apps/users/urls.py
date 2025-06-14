from django.urls import path
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from .views import marquer_absence

from . import views


urlpatterns = [
    path('', views.home, name='home'),
    
    
    path('client_dashboard/', views.home_dashboard, name='home_dashboard'),
    path('contact/', views.contact, name='contact'),
    
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),

    path('activité/', views.activité, name='activité'),
    path('réservation/', views.réservation, name='réservation'),

    path('dashboard/', views.dashbord, name='dashboard'),
    path('dashboard/seances', views.client_seances, name='mes_seances'),
    path('dashboard/abonnements', views.client_abonnements, name='mes_abonnements'),
    path('dashboard/cours', views.client_cours, name='mes_cours'),
    path('dashboard/profile/<int:client_id>/', views.client_profile, name='client_profile'),
    path('abonnements/', views.abonnements, name='abonnements'),



    #Admin (AYA OUZARF)
    path('admin1/admin_dashboard/', views.home_dashboard, name='home_dashboard'),
    path('abonnements_client/', views.lister_clients_abonnements, name='lister_clients_abonnements'),
    
    path('abonnements_client/gerer_abonnements/', views.gerer_abonnements, name='gerer_abonnements'),
    
    path('abonnements_client/ajouter/', views.ajouter_abonnement, name='ajouter_abonnement'),
    path('abonnements_client/modifier/<int:id_abonnement>/', views.modifier_abonnement, name='modifier_abonnement'),
    path('abonnements_client/supprimer/<int:id_abonnement>/', views.supprimer_abonnement, name='supprimer_abonnement'),


    #path('admin/abonnements/ajouter/', views.admin_ajouter_abonnement, name='admin_ajouter_abonnement'),

    path('comptes/', views.gerer_comptes, name='gerer_comptes'),
     
    path('comptes/ajouter/', views.ajouter_compte, name='ajouter_compte'),
    path('comptes/modifier/<int:id_user>/', views.modifier_compte, name='modifier_compte'),
    path('comptes/supprimer/<int:id_user>/', views.supprimer_compte, name='supprimer_compte'), 

    path('profil/myprofil/', views.profil_view, name='profil_view'),
    path('profil/modifier_profil/', login_required(views.modifier_profil), name='modifier_profil'),
    
    
    
    #Coach (AYA OUZARF)
    path('coach/coach_dashboard/', views.home_dashboard, name='home_dashboard'),

    path('coach/profil/myprofil/', views.profil_view_coach, name='profil_view_coach'),
    #path('coach/profil/modifier_profil/', views.modifier_profil_coach, name='modifier_profil_coach'),
   
    path('coach/profil/modifier_profil/', login_required(views.modifier_profil_coach), name='modifier_profil'),

    path('coach/absence/liste_absences/', views.liste_absences, name='liste_absences'),
    path('coach/absence/marquer_absence/', views.marquer_absence, name='marquer_absence'),


]


