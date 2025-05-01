from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    
    path('', views.home, name='home'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('coach_dashboard/', views.coach_dashboard, name='coach_dashboard'),
    path('user_dashboard/', views.user_dashboard, name='user_dashboard'),
    path('contact/', views.contact, name='contact'),
    
    path('admin_dashboard/', views.home_dashboard, name='home_dashboard'),
    path('coach_dashboard/', views.home_dashboard, name='home_dashboard'),
    path('client_dashboard/', views.home_dashboard, name='home_dashboard'),
    
    path('contact/', views.contact, name='contact'),

    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),

    path('profile/', views.profile, name='profile'),

    path('activité/', views.activité, name='activité'),
    path('réservation/', views.réservation, name='réservation'),
    path('abonnement/', views.abonnement, name='abonnement'),
    path('qui_sommes_nous/', views.qui_sommes_nous, name='qui_sommes_nous'),

 
]   



