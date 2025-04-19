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

    path('dashboard/', views.dashbord, name='dashboard'),#ouardia
    path('dashboard/seances', views.client_seances, name='mes_seances'),#ouardia
    path('dashboard/abonnements', views.client_abonnements, name='mes_abonnements'),#ouardia
    path('dashboard/cours', views.client_cours, name='mes_cours'),#ouardia
    path('dashboard/profile/<int:client_id>/', views.client_profile, name='client_profile'),#ouardia
    path('abonnements/', views.abonnements, name='abonnements'),#ouardia
    path('dashboard/profile/<int:client_id>/update_image/', views.update_profile_image, name='upload_profile_image'),#ouardia
    path('dashboard/profile/<int:client_id>/update_data/', views.update_client_data, name='update_client_data'),#ouardia

]


