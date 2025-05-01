import re
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib.auth import get_user_model
from .forms import AbonnementForm
from apps.users.models import Abonnement, Participer
from django.contrib import messages
from django.http import HttpResponse
from .models import Abonnement, Objectif, Participer, Performance_Objectif  # importe tes modèles
from django.urls import reverse
from django.http import JsonResponse
from .models import CoursLimite, Reserver
from datetime import date, timedelta
from django.views.decorators.csrf import csrf_exempt



from django.shortcuts import render, redirect,  get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import *
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
# ==============================
# 🌍 VUES GÉNÉRALES
# ==============================
# views.py
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import json

@require_POST
def update_profile_image(request, client_id):
    try:
        client = User.objects.get(pk=client_id)
        if 'image_profil' in request.FILES:
            client.image_profil = request.FILES['image_profil']
            client.save()
            return JsonResponse({
                'success': True,
                'new_image_url': client.image_profil.url
            })
        return JsonResponse({'success': False, 'error': 'No image provided'}, status=400)
    except User.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Client not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
#/////////////////////////////
@require_POST
def update_client_data(request, client_id):
    client = get_object_or_404(User, pk=client_id)
    
    try:
        # Mise à jour des données uniquement
        client.nom = request.POST.get('nom')
        client.date_de_naissance = request.POST.get('date_de_naissance')
        client.save()
        
        messages.success(request, 'Informations mises à jour avec succès!')
    except Exception as e:
        messages.error(request, f'Erreur lors de la mise à jour: {str(e)}')
    
    return redirect('client_profile', client_id=client.id_user)


@login_required
def home_dashboard(request):
    user=request.user
    
    if user.is_admin():
        return render(request, 'users/home_dash.html',{'user':user})  # Assurez-vous que cette vue existe
    elif user.is_coach():
        return render(request, 'users/home_dash.html',{'user':user})  # Assurez-vous que cette vue existe
    else :
        print({"client connecte"})
        return render(request, 'users/home_dash.html',{'user':user})  # Assurez-vous que cette vue existe


def home(request):
    return render(request, 'gym_management/home.html')

# Vue pour la page de contact
def contact(request):
    return render(request, 'gym_management/contact.html')




def activité(request):
    return render(request, 'gym_management/activité.html')#wahiba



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





from django.core.exceptions import ValidationError
from django.core.validators import validate_email
import re

@csrf_exempt
def register(request):
    if request.method == 'POST':
        login_user = request.POST.get('login')
        password = request.POST.get('password')
        nom = request.POST.get('nom')
        datee = request.POST.get('date_de_naissance')
        obje = request.POST.get('objectif')
        
        # Validation des champs
        errors = {}
        
        # Validation de l'email/login
        try:
            validate_email(login_user)
        except ValidationError:
            errors['login'] = "Veuillez entrer une adresse email valide"
        
        # Validation du mot de passe
        if not password:
            errors['password'] = "Le mot de passe est requis"
        else:
            if len(password) < 8:
                errors['password'] = "Le mot de passe doit contenir au moins 8 caractères"
            if not re.search(r'[A-Z]', password):
                errors['password'] = "Le mot de passe doit contenir au moins une majuscule"
            if not re.search(r'[a-z]', password):
                errors['password'] = "Le mot de passe doit contenir au moins une minuscule"
            if not re.search(r'[0-9]', password):
                errors['password'] = "Le mot de passe doit contenir au moins un chiffre"
            if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
                errors['password'] = "Le mot de passe doit contenir au moins un caractère spécial"
        
        # Si des erreurs, on les affiche
        if errors:
            return render(request, 'users/register.html', {'errors': errors})
        
        try:
            # Création de l'utilisateur
            user = User.objects.create_user(
                login=login_user, 
                password=password, 
                nom=nom,
                date_de_naissance=datee, 
                role='client'
            )
            
            # Gestion de l'objectif
            try:
                ob = Objectif.objects.get(titre=obje)
            except Objectif.DoesNotExist:
                ob = Objectif(titre=obje)
                ob.save()
            
            # Création de la performance objectif
            Per_obj = Performance_Objectif(
                client=user,
                objectif=ob,
                date_creation=timezone.now(),
                est_atteint=False
            )
            Per_obj.save()
            
            # Authentification
            login(request, user)
            
            return redirect('client_profile', client_id=user.id_user)
            
        except Exception as e:
            # Gestion des erreurs de création utilisateur
            errors['general'] = f"Une erreur est survenue: {str(e)}"
            return render(request, 'users/register.html', {'errors': errors})
    
    return render(request, 'users/register.html')




# Vue pour la connexion

@csrf_exempt
def login_view(request):
    if request.method == 'POST':
        # Récupérer les informations du formulaire
        login_input = request.POST.get('login')  # Utiliser .get() pour éviter KeyError
        password_input = request.POST.get('password')

        # Authentifier l'utilisateur
        user = authenticate(request, username=login_input, password=password_input)

        if user is not None:
            # Authentifier l'utilisateur
            login(request, user)

            return redirect('home_dashboard') 
        
          
        else:
            return render(request, 'users/login.html', {
                'error_message': "Nom d'utilisateur ou mot de passe incorrect."
            })
           
    return render(request, 'users/login.html')


   
# @login_required
def dashbord(request):
    user = request.user 

    if user.is_admin():
        return redirect('admin_dashboard')
    elif user.is_coach():
        return redirect('coach_dashboard')
    elif user.is_client():
        return client_dashboard(request)
    else:

         return redirect('login') 

    
    

# Vue pour la déconnexion
def logout_view(request):  # Renommé pour éviter le conflit avec logout de Django
    logout(request)
    return redirect('login')  # Redirection vers la page de connexion

# ==============================
# 🏋️ TABLEAUX DE BORD (DASHBOARDS)
# ==============================
# views.py


def admin_dashboard(request):
    return render(request, 'gym_management/admin_dashboard.html')

def coach_dashboard(request):
    return render(request, 'gym_management/coach_dashboard.html')


def user_dashboard(request):
    return render(request, 'gym_management/user_dashboard.html')



from django.urls import reverse
from django.http import JsonResponse

def abonnement(request):
    if request.method == "POST":
        type_abonnement = request.POST.get("type_abonnement")
        duree = request.POST.get("duree")
        mode_paiement = request.POST.get("paiement")

        prix = 0
        if type_abonnement == "essentielle":
            prix = 200
        elif type_abonnement == "plus":
            prix = 300
        elif type_abonnement == "premium":
            prix = 400

        if mode_paiement == "presentiel":
            # Paiement sur place -> On crée immédiatement l'abonnement et la participation

            if request.user.is_authenticated and request.user.role == 'client':
                client = request.user
            else:
                try:
                    client = User.objects.get(username="wahiba")
                except User.DoesNotExist:
                    client = User.objects.create_user(
                        username="wahiba",
                        password="wahiba0000",
                        role="client",
                        nom="Wahiba",
                        date_de_naissance="2000-01-01"
                    )

            abonnement = Abonnement.objects.create(
                prix=prix,
                type=type_abonnement,
                duree=duree
            )

            participer = Participer.objects.create(
                client=client,
                abonnement=abonnement,
                date=timezone.now(),
                est_actif=True
            )

            messages.info(request, "Veuillez vous présenter pour compléter le paiement.")
            return redirect('success')

        elif mode_paiement == "carte":
            # Paiement par carte -> Rediriger vers Stripe

            request.session['type_abonnement'] = type_abonnement
            request.session['duree'] = duree
            request.session['prix'] = prix

            return redirect('checkout')  # on envoie vers la page avec bouton Stripe

        else:
            messages.error(request, "Mode de paiement inconnu.")
            return redirect('abonnement')

    return render(request, 'gym_management/abonnement.html')


# Dictionnaire des disponibilités
DISPONIBILITES = {
    "Yoga": {"Lundi": "10:00AM - 11:30AM", "Mardi": "2:00PM - 3:30PM"},
    "Jiu-Jitsu Brésilien": {"Jeudi": "2:00PM - 3:30PM", "Vendredi": "10:00AM - 11:30AM"},
    "CrossFit": {"Lundi": "2:00PM - 3:30PM", "Mardi": "10:00AM - 11:30AM"},
    "TRX": {"Mercredi": "10:00AM - 11:30AM", "Vendredi": "2:00PM - 3:30PM"},
}

from django.contrib.auth.hashers import make_password  # pour hasher le mot de passe

def réservation(request):
    if request.method == 'POST':
        course = request.POST.get('course')
        day = request.POST.get('day')
        
        # Vérifier si le cours est bien disponible ce jour-là
        if course not in DISPONIBILITES or day not in DISPONIBILITES[course]:
            messages.error(request, "Ce cours n'est pas disponible ce jour-là.")
            return redirect('réservation')

        # Trouver la prochaine date correspondant au jour choisi
        today = date.today()
        days = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
        target_weekday = days.index(day)
        delta_days = (target_weekday - today.weekday() + 7) % 7
        next_date = today + timedelta(days=delta_days)

        # Récupérer ou créer le CoursLimite pour cette date
        cours_limite, created = CoursLimite.objects.get_or_create(date=next_date)

        # Vérifier si l'utilisateur est authentifié et a le rôle "client"
        if request.user.is_authenticated and getattr(request.user, 'role', None) == 'client':
            client = request.user
        else:
            # Créer un utilisateur "wahiba" si besoin
            client, created = User.objects.get_or_create(
                username="wahiba",
                defaults={
                    'password': make_password('wahiba0000'),  # mot de passe hashé !
                    'role': 'client',
                    'nom': 'Wahiba',
                    'date_de_naissance': '2000-01-01',
                }
            )

        # Maintenant que le client est sûr, on peut ajouter
        if client.id is not None:
            if len(cours_limite.get_liste_principale()) < 20:
                cours_limite.add_to_liste_principale(client.id)
                messages.success(request, "Votre réservation a été confirmée dans la liste principale.")
            else:
                cours_limite.add_to_liste_attente(client.id)
                messages.info(request, "La liste principale est complète. Vous avez été ajouté à la liste d'attente.")
            
            cours_limite.save()  # penser à sauvegarder après modification !

            # Créer la réservation
            Reserver.objects.create(client=client, cours=cours_limite)
        else:
            messages.error(request, "Erreur : impossible de récupérer votre identifiant utilisateur.")
        
        return redirect('réservation')

    return render(request, 'gym_management/réservation.html')
def client_dashboard(request):
    user = request.user  # Client connecté

    # Abonnement actif
    abonnement_actif = Participer.objects.filter(client=user, est_actif=True).order_by('-date').first()

    # Prochaines séances
    prochaines_seances = (
        Effectuer.objects
        .filter(client=user, seance__date__gte=timezone.now().date())
        .select_related('seance')
        .order_by('seance__date')[:3]
    )

    # Cours réservés
    cours_reserves = (
        Reserver.objects
        .filter(client=user, cours__date__gte=timezone.now().date())
        .select_related('cours')
        .order_by('cours__date')
    )

    # 🔔 Notifications reçues
    notifications = Recevoir.objects.filter(client=user).select_related('notification')
    nombre_notifications = notifications.count()

    # 💬 Tous les messages (si liés au client via une autre logique, sinon afficher tous)
    messages = Message.objects.all().order_by('-date')[:5]

    return render(request, 'gym_management/client_dashboard.html', {
        'utilisateur': user,
        'abonnement_actif': abonnement_actif,
        'prochaines_seances': prochaines_seances,
        'cours_reserves': cours_reserves,
        'notifications': notifications,
        'nombre_notifications': nombre_notifications,
        'messages': messages,
    })



#========================================================

@login_required
def client_abonnements(request):
   
    abonnements = Participer.objects.filter(
      client=request.user,
        est_actif=True
    ).select_related('abonnement')  # Optimise la requête
    
    return render(request, 'client/mes_abonnements.html', {
        'abonnements': abonnements,
        'title': 'Mes Abonnements'
    })

from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Effectuer, Seance  # Importez vos modèles

@login_required
def client_seances(request):
    # Version corrigée
    seances = Effectuer.objects.filter(
        client=request.user,
        seance__date__gte=timezone.now()  # Filtre les séances futures
    ).select_related('seance').order_by('seance__date')  # Tri par date
    
    return render(request, 'client/mes_seances.html', {
        'seances': seances,
        'title': 'Mes Séances'
    })


@login_required
def client_cours(request):
    # Récupère toutes les réservations du client connecté
    reservations = Reserver.objects.filter(client=request.user).select_related('cours').order_by('cours__date')
    
    # Prépare les données pour le template
    cours_reserves = []
    for reservation in reservations:
        cours = reservation.cours
        # Détermine la situation du client
        if str(request.user.id) in (cours.list_principale or '').split(','):
            situation = "Liste principale"
        elif str(request.user.id) in (cours.list_attendee or '').split(','):
            situation = "Liste dattente"
        else:
            situation = "Non confirmé"
        
        cours_reserves.append({
            'id_cours': cours.id_cours,
            'date': cours.date,
            'situation': situation,
            'cours_obj': cours  # Objet complet au cas où
        })
    
    return render(request, 'client/mes_reservations.html', {
        'cours_reserves': cours_reserves,
        'title': 'Mes Réservations de Cours'
    })

def abonnements(request):
    abonnements = Abonnement.objects.all()
    return render(request, 'gym_management/abonnements.html', {'abonnements': abonnements})

def client_profile(request, client_id):
    # Récupère le client par son ID
    client = get_object_or_404(User, id_user=client_id)
    
    # Rends la page avec les informations du client
    return render(request, 'client/client_profile.html', {'client': client})

#===================================================
def tableau_de_bord(request):
    poids = Poids.objects.filter(user=request.user).order_by('-date')
    performances = Performance_Objectif.objects.filter(user=request.user)
    absences = Absence.objects.filter(user=request.user)
    objectifs = Objectif.objects.filter(user=request.user)
    seances = Seance.objects.filter(user=request.user)

    return render(request, "dashboard/index.html", {
        "poids": poids,
        "performances": performances,
        "absences": absences,
        "objectifs": objectifs,
        "seances": seances
    })
