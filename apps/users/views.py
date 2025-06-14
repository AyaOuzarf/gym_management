from django.shortcuts import render, redirect,  get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import *
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from .models import User
 # Tu peux créer ce formulaire ensuite
from .forms import UserCreateForm
from .forms import UserUpdateForm
from .forms import AbonnementForm

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import AbsenceForm
from .models import Absence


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
@login_required
def home_dashboard(request):
    user=request.user
    
    if user.is_admin():
        return render(request, 'admin1/admin_dashboard.html',{'user':user})  # Assurez-vous que cette vue existe
    elif user.is_coach():
        return render(request, 'coach/coach_dashboard.html',{'user':user})  # Assurez-vous que cette vue existe
    else :
        print({"client connecte"})
        return render(request, 'users/home_dash.html',{'user':user})  # Assurez-vous que cette vue existe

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
    return render(request, 'client/client_profile.html', {'client': client})\
    
##########################################################################################
    #Aya OUZARF (Admin)
##########################################################################################
from django.shortcuts import render, redirect
from .models import User, Participer, Abonnement

def lister_clients_abonnements(request):
    # Si le formulaire est soumis (POST), on met à jour les statuts
    if request.method == 'POST':
        participations = Participer.objects.all()
        for participation in participations:
            checkbox_name = f"participation_{participation.id}"
            participation.est_actif = checkbox_name in request.POST
            participation.save()
        return redirect('lister_clients_abonnements')

    # Sinon (GET), on prépare les données pour l'affichage
    clients = User.objects.filter(role='client')
    clients_abonnements = []

    for client in clients:
        participations = Participer.objects.filter(client=client)
        abonnements_details = []

        for participation in participations:
            abonnement = participation.abonnement
            abonnements_details.append({
                'abonnement_nom': abonnement.nom_abonnement,
                'abonnement_prix': abonnement.prix,
                'abonnement_type': abonnement.type,
                'abonnement_duree': abonnement.duree,
                'participation_date': participation.date,
                'est_actif': participation.est_actif,
                'participation_id': participation.id 
            })

        clients_abonnements.append({
            'client': client,
            'abonnements': abonnements_details
        })

    return render(request, 'admin1/abonnements_client/liste.html', {'clients_abonnements': clients_abonnements})


# views.py
from django.shortcuts import render, redirect, get_object_or_404
from .models import Abonnement
from .forms import AbonnementForm

# Afficher tous les abonnements
def gerer_abonnements(request):
    abonnements = Abonnement.objects.all()
    return render(request, 'admin1/abonnements_client/gerer_abonnements.html', {'abonnements': abonnements})

# Ajouter un abonnement
def ajouter_abonnement(request):
    if request.method == 'POST':
        form = AbonnementForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_abonnements')
    else:
        form = AbonnementForm()
    return render(request, 'admin1/abonnements_client/ajouter_modifier_abonnement.html', {'form': form, 'titre': 'Ajouter un abonnement'})

# Modifier un abonnement
def modifier_abonnement(request, id_abonnement):
    abonnement = get_object_or_404(Abonnement, id_abonnement=id_abonnement)
    if request.method == 'POST':
        form = AbonnementForm(request.POST, instance=abonnement)
        if form.is_valid():
            form.save()
            return redirect('gerer_abonnements')
    else:
        form = AbonnementForm(instance=abonnement)
    return render(request, 'admin1/abonnements_client/ajouter_modifier_abonnement.html', {'form': form, 'titre': 'Modifier l\'abonnement'})

from django.shortcuts import render, get_object_or_404, redirect
from .models import Abonnement  # importe ton modèle Abonnement

def supprimer_abonnement(request, id_abonnement):
    abonnement = get_object_or_404(Abonnement, id_abonnement=id_abonnement)

    if request.method == 'POST':
        abonnement.delete()
        return redirect('gerer_abonnements')  # nom de l’URL de redirection

    return render(request, 'admin1/abonnements_client/supprimer_abonnement.html', {'abonnement': abonnement})

#////////////////////////////////////////////////////////////////////////////////

def gerer_comptes(request):
    clients = User.objects.filter(role='client')
    coachs = User.objects.filter(role='coach')
    admins = User.objects.filter(role='admin')
    return render(request, 'admin1/comptes/liste.html', {
        'clients': clients,
        'coachs': coachs,
        'admins': admins,
    })



def ajouter_compte(request):
    if request.method == 'POST':
        form = UserCreateForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect('gerer_comptes')
    else:
        form = UserCreateForm()

    return render(request, 'admin1/comptes/ajouter_modifier_compte.html', {'form': form, 'titre': 'Ajouter un compte'})


def modifier_compte(request, id_user):
    utilisateur = get_object_or_404(User, id_user=id_user)
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, request.FILES, instance=utilisateur)
        if form.is_valid():
            form.save()
            return redirect('gerer_comptes')
    else:
        form = UserUpdateForm(instance=utilisateur)
    return render(request, 'admin1/comptes/ajouter_modifier_compte.html', {'form': form, 'titre': 'Modifier le compte'})


def supprimer_compte(request, id_user):
    utilisateur = get_object_or_404(User, id_user=id_user)
    if request.method == 'POST':
        utilisateur.delete()
        return redirect('gerer_comptes')
    return render(request, 'admin1/comptes/supprimer_compte.html', {'utilisateur': utilisateur})


def profil_view(request):
    # Récupérer l'utilisateur connecté
    user = request.user
    return render(request, 'admin1/profil/myprofil.html', {'user': user})

@login_required
def modifier_profil(request):
    user = request.user
    if request.method == "POST":
        form = UserUpdateForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre profil a été mis à jour avec succès.")
            return redirect('login')  # 🔁 Redirige vers la page de connexi
    else:
        form = UserUpdateForm(instance=user)
    return render(request, 'admin1/profil/modifier_profil.html', {'form': form})

##########################################################################################
    #Aya OUZARF (Coach)
##########################################################################################

from django.contrib import messages
from django.shortcuts import render, redirect

def profil_view_coach(request):
    # Récupérer l'utilisateur connecté
    user = request.user
    return render(request, 'coach/profil/myprofil.html', {'user': user})


from django.contrib.auth.decorators import login_required

@login_required
def modifier_profil_coach(request):
    user = request.user
    if request.method == "POST":
        form = UserUpdateForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre profil a été mis à jour avec succès. Veuillez vous reconnecter.")
            return redirect('login')  # 🔁 Redirige vers la page de connexion
    else:
        form = UserUpdateForm(instance=user)
    return render(request, 'coach/profil/modifier_profil.html', {'form': form})

# Vue pour lister toutes les absences

def liste_absences(request):
    absences = Absence.objects.select_related('client', 'seance').all().order_by('-seance__date')  # Tri par la date de la séance
    return render(request, 'coach/absence/liste_absences.html', {'absences': absences})

# Vue pour marquer une nouvelle absence

def marquer_absence(request):
    if request.method == 'POST':
        form = AbsenceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('liste_absences')
    else:
        form = AbsenceForm()
    
    return render(request, 'coach/absence/marquer_absence.html', {'form': form})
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