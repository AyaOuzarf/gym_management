from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User

# ==============================
# 🌍 VUES GÉNÉRALES
# ==============================

# Vue pour la page d'accueil
def home(request):
    return render(request, 'gym_management/home.html')

# Vue pour la page de contact
def contact(request):
    return render(request, 'gym_management/contact.html')

def réservation(request):
    return render(request, 'gym_management/réservation.html')#wahiba

def activité(request):
    return render(request, 'gym_management/activité.html')#wahiba

def abonnement(request):
    return render(request, 'gym_management/abonnement.html')#wahiba

def qui_sommes_nous(request):
    return render(request, 'gym_management/qui_sommes_nous.html') #wahiba

# ==============================
# 🔐 AUTHENTIFICATION & PROFIL
# ==============================

# Vue pour l'affichage du profil (nécessite une connexion)
@login_required
def profile(request):
    return render(request, 'users/profile.html')

# Vue pour l'inscription (formulaire d'inscription)
def register(request):
    return render(request, 'users/register.html')

# Vue pour la connexion
def login_view(request):  # Renommé pour éviter le conflit avec la fonction login de Django
   

    return render(request, 'users/login.html')  # Rechargement de la page en cas d'échec

# Vue pour la déconnexion
def logout_view(request):  # Renommé pour éviter le conflit avec logout de Django
    logout(request)
    return redirect('login')  # Redirection vers la page de connexion

# ==============================
# 🏋️ TABLEAUX DE BORD (DASHBOARDS)
# ==============================


def dashboard(request):
    return render(request, 'gym_management/dashboard.html')

def coach_dashboard(request):
    return render(request, 'gym_management/coach_dashboard.html')


def user_dashboard(request):
    return render(request, 'gym_management/user_dashboard.html')
