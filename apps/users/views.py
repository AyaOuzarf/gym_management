from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User

# ==============================
# 🌍 VUES GÉNÉRALES  
# ==============================
#cc
# Vue pour la page d'accueil
def home(request):
    return render(request, 'gym_management/home.html')

# Vue pour la page de contact
def contact(request):
    return render(request, 'gym_management/contact.html')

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
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Authentification de l'utilisateur
        user = authenticate(request, username=username, password=password)
        
        if user:
            login(request, user)  # Connexion de l'utilisateur
            
            # Rediriger en fonction du rôle de l'utilisateur
            if user.role == "admin":
                return redirect('dashboard')  # Redirection vers l'admin
            elif user.role == "coach":
                return redirect('coach_dashboard')  # Redirection vers le coach
            else:
                return redirect('user_dashboard')  # Redirection vers l'utilisateur normal

    return render(request, 'users/login.html')  # Rechargement de la page en cas d'échec

# Vue pour la déconnexion
def logout_view(request):  # Renommé pour éviter le conflit avec logout de Django
    logout(request)
    return redirect('login')  # Redirection vers la page de connexion

# ==============================
# 🏋️ TABLEAUX DE BORD (DASHBOARDS)
# ==============================

# Vérifie si l'utilisateur est un admin
def is_admin(user):
    return user.is_authenticated and user.role == "admin"

# Tableau de bord pour l'administrateur (accessible uniquement aux admins)
@login_required
@user_passes_test(is_admin)
def dashboard(request):
    return render(request, 'gym_management/dashboard.html')

# Tableau de bord pour le coach (nécessite une connexion)
@login_required
def coach_dashboard(request):
    return render(request, 'gym_management/coach_dashboard.html')

# Tableau de bord pour l'utilisateur (nécessite une connexion)
@login_required
def user_dashboard(request):
    return render(request, 'gym_management/user_dashboard.html')
