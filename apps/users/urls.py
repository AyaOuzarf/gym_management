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
    path('réservation/', views.réservation, name='réservation'),
<<<<<<< HEAD

    path('dashboard/', views.dashbord, name='dashboard'),
    path('dashboard/seances', views.client_seances, name='mes_seances'),
    path('dashboard/abonnements', views.client_abonnements, name='mes_abonnements'),
    path('dashboard/cours', views.client_cours, name='mes_cours'),
    path('dashboard/profile/<int:client_id>/', views.client_profile, name='client_profile'),
    path('abonnements/', views.abonnements, name='abonnements'),

=======
    path('abonnement/', views.abonnement, name='abonnement'),
    path('qui_sommes_nous/', views.qui_sommes_nous, name='qui_sommes_nous'),
>>>>>>> wahiba
]


