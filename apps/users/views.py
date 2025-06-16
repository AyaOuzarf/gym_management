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
from .models import User
 # Tu peux créer ce formulaire ensuite
from .forms import UserCreateForm
from .forms import UserUpdateForm
from .forms import AbonnementForm

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import AbsenceForm
from .models import Absence

################ wahiba ##########

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from .models import Programme, Performance_Objectif

from .form_mssg import MessageForm 

 

from .models import PrivateMessage  # et non Message

from .models import Message
from datetime import date



from django.contrib import messages

@login_required(login_url='login')
def envoyer_message(request):
    if request.method == 'POST':
        contenu = request.POST.get('message')
        objectif = request.POST.get('subject')
        client = request.user  # L'utilisateur connecté

        # Création d'un nouveau message
        Message.objects.create(
            contenu=contenu,
            date=date.today(),
            objectif=objectif,
            client=client
        )

        # Ajouter le message de succès
        messages.success(request, "Votre message a été envoyé avec succès !")

        return redirect('home_dashboard')  # redirige vers la même vue où le message sera affiché


from django.contrib.auth import get_user_model
User = get_user_model()


from django.contrib import messages
@login_required(login_url='login')
def contacter_coach(request):
    try:
        coach = User.objects.get(id_user=10, role='coach')  
    except User.DoesNotExist:
        coach = None

    return render(request, 'gym_management/contacter_coach.html', {
        'coach': coach
    })

@login_required(login_url='login')
def send_message(request):
    receiver_user = None

    if request.method == 'POST':
        form = MessageForm(request.POST)
        receiver_id = request.POST.get('receiver_id')

        if receiver_id:
            receiver_user = get_object_or_404(User, id_user=receiver_id, role='coach')

        if form.is_valid() and receiver_user:
            message = form.save(commit=False)
            message.sender = request.user
            message.receiver = receiver_user
            message.save()

            #  message flash
            messages.success(request, "Votre message a été envoyé au coach avec succès.")
            return redirect(request.path + f"?to={receiver_id}")  # recharge la page
        else:
            print(" Formulaire invalide ou destinataire introuvable")

    else:
        coach_id = request.GET.get('to')
        if coach_id:
            try:
                receiver_user = User.objects.get(id_user=coach_id, role='coach')
            except User.DoesNotExist:
                pass

        form = MessageForm()

    return render(request, 'gym_management/send_message.html', {
        'form': form,
        'receiver_user': receiver_user
    })


 
from django.utils import timezone
from django.utils import timezone

@login_required(login_url='login')
def chat(request, user_id):
    other_user = get_object_or_404(User, id_user=user_id)

    messages_list = PrivateMessage.objects.filter(
        models.Q(sender=request.user, receiver=other_user) |
        models.Q(sender=other_user, receiver=request.user)
    ).order_by('timestamp')

    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            message = PrivateMessage.objects.create(
                sender=request.user,
                receiver=other_user,
                subject="Message privé",
                content=content
            )

            # 🔔 Créer la notification
            notification = Notification.objects.create(
                contenu=f"Nouveau message de {request.user.nom}",
                date=timezone.now().date(),
                source=request.user.role
            )

            # 📥 Créer l’entrée dans Recevoir
            if other_user.role == 'client':  # sécurité : s'assurer que le destinataire est bien un client
                Recevoir.objects.create(
                    client=other_user,
                    notification=notification
                )

            return redirect('chat', user_id=other_user.id_user)

    return render(request, 'gym_management/chat.html', {
        'other_user': other_user,
        'messages': messages_list
    })




@login_required(login_url='login')
def coach_messages(request):
    # Récupère les clients avec lesquels le coach a échangé
    clients_ids = PrivateMessage.objects.filter(receiver=request.user).values_list('sender', flat=True).distinct()
    clients = User.objects.filter(id_user__in=clients_ids)

    return render(request, 'gym_management/coach_messages.html', {
        'clients': clients,
    })


@login_required(login_url='login')
def get_chat_messages(request, client_id):
    client = get_object_or_404(User, id_user=client_id)
    messages = PrivateMessage.objects.filter(
        models.Q(sender=request.user, receiver=client) |
        models.Q(sender=client, receiver=request.user)
    ).order_by('timestamp')
    return render(request, 'gym_management/chat_partial.html', {
        'messages': messages,
        'client': client
    })

@login_required(login_url='login')
def programme(request):
    if request.user.role != 'client':
        return redirect('home')

    performance = Performance_Objectif.objects.filter(client=request.user).last()
    if not performance:
        return render(request, 'gym_management/programme_non_defini.html')

    objectif = performance.objectif
    programme = Programme.objects.filter(objectif=objectif).first()
    if not programme:
        return render(request, 'gym_management/programme_non_defini.html')

    # Récupération sécurisée du coach lié au programme
    coach_user = User.objects.filter(pk=programme.coach_id).first()  # 🔁 CHANGÉ ICI

    print("Programme récupéré :", programme)
    print("Coach lié au programme :", coach_user)
    print("🧠 programme.coach_id =", programme.coach_id)

    return render(request, 'gym_management/programme.html', {
        'programme': programme,
        'coach': coach_user  # 👈 coach transmis au template
    })

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
import re

from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import json
from django.db.models import Avg, Max
# ==============================
# 🌍 VUES GÉNÉRALES
# ==============================
# views.py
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

def programme_non_defini(request):
    return render(request, 'gym_management/programme_non_defini.html') #wahiba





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
        
        sexe=request.POST.get('sexe')
        # Validation des champs
        choix = request.POST.get('objectif_choice')
        autre = request.POST.get('objectif_autre')

        if choix == 'Autre':
            objectif_final = autre
        else:
            objectif_final = choix
            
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
                sexe=sexe,
                nom=nom,
                date_inscription=datetime.now().date(),
                date_de_naissance=datee, 
                role='client'
            )
            
            # Gestion de l'objectif
            try:
                ob = Objectif.objects.get(titre=objectif_final)
            except Objectif.DoesNotExist:
                ob = Objectif(titre=objectif_final)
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
def logout_view(request):
    # Déconnexion de l'utilisateur
    logout(request)
    
    # Redirection vers la page d'accueil avec un paramètre de redirection
    return redirect('home', permanent=True)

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

@login_required(login_url='login')
def abonnement(request):
    type_abonnement_initial = request.GET.get('type') or request.session.pop('type_abonnement_redirect', None)

    if request.method == "POST":
        type_abonnement = request.POST.get("type_abonnement")
        dure_abonn = request.POST.get("dure_abonn")
        mode_paiement = request.POST.get("paiement")

        duree=0
        if dure_abonn == "1 mois":
            duree = 30
        elif dure_abonn == "6 mois":
            duree = 210
        elif dure_abonn == "1 an":
            duree = 425

        prix = 0
        if type_abonnement == "essentielle":
            prix = 200
        elif type_abonnement == "plus":
            prix = 300
        elif type_abonnement == "premium":
            prix = 400

        client = request.user  # Utilisateur connecté

        if mode_paiement == "presentiel":
            # Paiement sur place → Créer immédiatement l'abonnement et la participation
            abonnement = Abonnement.objects.create(
                prix=prix,
                type=type_abonnement,
                duree=duree
            )

            Participer.objects.create(
                client=client,
                abonnement=abonnement,
                date=timezone.now(),
                est_actif=False
            )

            messages.info(request, "Veuillez vous présenter pour compléter le paiement.")
            return redirect('abonnement')

        elif mode_paiement == "carte":
            # Paiement par carte → Redirection vers Stripe
            request.session['type_abonnement'] = type_abonnement
            request.session['duree'] = duree
            request.session['prix'] = prix
            return redirect('checkout')

        else:
            messages.error(request, "Mode de paiement inconnu.")
            return redirect('abonnement')

    return render(request, 'gym_management/abonnement.html', {
        'type_abonnement_initial': type_abonnement_initial
    })

def rediriger_abonnement(request):
    type_abonnement = request.GET.get('type', '')

    if not request.user.is_authenticated:
        # Sauvegarde le choix temporairement
        request.session['type_abonnement_redirect'] = type_abonnement
        return redirect('login')  # Redirige vers la page de connexion

    return redirect(f'/abonnement/?type={type_abonnement}')  # Redirige vers l’abonnement avec préselection

# Dictionnaire des disponibilités
DISPONIBILITES = {
    "Yoga": {"Lundi": "10:00AM - 11:30AM", "Mardi": "2:00PM - 3:30PM"},
    "Jiu-Jitsu Brésilien": {"Jeudi": "2:00PM - 3:30PM", "Vendredi": "10:00AM - 11:30AM"},
    "CrossFit": {"Lundi": "2:00PM - 3:30PM", "Mardi": "10:00AM - 11:30AM"},
    "TRX": {"Mercredi": "10:00AM - 11:30AM", "Vendredi": "2:00PM - 3:30PM"},
}

from django.contrib.auth.hashers import make_password  # pour hasher le mot de passe

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import date, timedelta
from django.shortcuts import render, redirect

@login_required(login_url='login')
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

        client = request.user

        # Ajouter à la liste principale ou d'attente
        if client.pk is not None:
            if len(cours_limite.get_liste_principale()) < 3:
                cours_limite.add_to_liste_principale(client.pk)
                messages.success(request, "Votre réservation a été confirmée dans la liste principale.")
            else:
                cours_limite.add_to_liste_attente(client.pk)
                messages.info(request, "La liste principale est complète. Vous avez été ajouté à la liste d'attente.")

            cours_limite.save()

            # Créer la réservation
            Reserver.objects.create(client=client, cours=cours_limite)
        else:
            messages.error(request, "Erreur : utilisateur non valide.")

        return redirect('réservation')

    return render(request, 'gym_management/réservation.html')

def client_dashboard(request):
    user = request.user  # Client connecté

#     # Abonnement actif
    abonnement_actif = Participer.objects.filter(client=user, est_actif=True).order_by('-date').first()

    # Prochaines séances
    today = timezone.now().date()
    prochaines_seances =Effectuer.objects.filter(
    client=user,
    seance__date__gte=today
    ).select_related('seance').all()

#     # Cours réservés
    cours_reserves = (
        Reserver.objects
        .filter(client=user, cours__date__gte=today)
        .select_related('cours')
        .order_by('cours__date')
    )

    # 🔔 Notifications reçues
    notifications_non_vues = Recevoir.objects.filter(
        client=request.user,
        vue=False
    ).select_related('notification').order_by('-notification__date')


    # 💬 Tous les messages (si liés au client via une autre logique, sinon afficher tous)
    messages = Message.objects.all().order_by('-date')[:5]
# #==============\
    performances = Performance_Objectif.objects.filter(client=user)
    participations = Participer.objects.filter(client=user)
    
    # Stat 1 : Nombre de suivis physiques (performances effectuées)
    nb_performances = SuiviPhysique.objects.filter(client=user).count()

    # Stat 2 : Nombre total de séances (exemple avec un modèle 'Seance')
    nb_seances = Effectuer.objects.filter(client=user).count()

    # Stat 3 : Assiduité (exemple : % de séances effectuées vs planifiées)
    date_debut = timezone.now() - timedelta(days=30)  # 30 derniers jours
   # Utilisez 'seance__date' au lieu de 'date'
    seances_planifiees = Seance.objects.filter(
    date__gte=date_debut  # <- Correction ici
    ).count()
    seances_effectuees = Effectuer.objects.filter(client=user).count()
    
#     # Exemple d'assiduité : séances / nombre de jours depuis l'inscription
    total_jours = (timezone.now().date() - user.date_inscription).days

    assiduite = 0  # Valeur par défaut en cas d'erreur ou de division par 0

    if total_jours > 0:
        assiduite = (participations.count() / total_jours) * 100
    print(
    #     abonnement_actif,
           prochaines_seances,
           cours_reserves,
    #     notifications,
    #     nombre_notifications,
    #     messages,
    #     performances,
    #     participations,
    #     nb_performances,
    #     nb_seances,
    #     total_jours,
    #     assiduite
    )
#++++++++++++++++++++++++++\
    return render(request, 'gym_management/client_dashboard.html', {
        'utilisateur': user,
        'abonnement_actif': abonnement_actif,
        'prochaines_seances': prochaines_seances,
        'cours_reserves': cours_reserves,
        'notifications': notifications_non_vues,
        'nombre_notifications': notifications_non_vues.count(),
        'messages': messages,
        'performances': performances,
        'participations': participations,
        'nb_performances': nb_performances,
        'nb_seances': nb_seances,
        'total_jours': total_jours,
        'assiduite': assiduite 
    })
#++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def marquer_comme_atteint(request, id):
    performance = get_object_or_404(Performance_Objectif, id=id, client=request.user)
    performance.est_atteint = True
    performance.save()
    return redirect('client_dashboard')


#========================================================

@login_required
def client_abonnements(request):
    participations = Participer.objects.filter(client=request.user).select_related('abonnement')

    # Ajoute dynamiquement la date de fin à chaque participation
    for p in participations:
        p.date_fin = p.date + timedelta(days=p.abonnement.duree)

    return render(request, 'client/mes_abonnements.html', {
        'abonnements': participations,
        'title': "Mes Abonnements Actifs"
    })



@login_required


def client_seances(request):
    # Filtrer les séances dont la date est passée
    seances = Effectuer.objects.filter(
        client=request.user,
        seance__date__lt=timezone.now()  # < au lieu de >=
    ).select_related('seance').order_by('-seance__date')  # Tri par date décroissante (optionnel)

    return render(request, 'client/mes_seances.html', {
        'seances': seances,
        'title': 'Mes Séances Passées'
    })

from datetime import date
@login_required
def client_cours(request):
    user_id_str = str(request.user.id_user)

    # Récupère toutes les réservations jusqu'à aujourd'hui
    reservations = Reserver.objects.filter(
        client=request.user
    ).select_related('cours').order_by('-cours__date')
    print(reservations)
    cours_reserves = []
    if reservations:
        for reservation in reservations:
            cours = reservation.cours

        # Vérifie si l'utilisateur est dans la liste principale
            if user_id_str in (cours.list_principale or '').split(','):
                situation = "Liste principale"
            else :
                situation = "Liste dattende"
            cours_reserves.append({
                 'nom':cours.nom,
                'id_cours': reservation.id,
                'date': cours.date,
                'situation': situation,
                'cours_obj': cours
            })
       
        return render(request, 'client/mes_reservations.html', {
        'cours_reserves': cours_reserves,
        'title': 'Mes Cours '
           })
    else:
        return render(request, 'client/mes_reservations.html')
    




def abonnements(request):
    abonnements = Abonnement.objects.all()
    return render(request, 'gym_management/abonnements.html', {'abonnements': abonnements})


 # à créer si ce n’est pas fait

def client_profile(request, client_id):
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


    dernier_suivi = SuiviPhysique.objects.filter(client=client).order_by('-date').first()
    dernier_perf = Performance_Objectif.objects.filter(client=client).order_by('-date_creation').first()
    dernier_objectif = None
    dernier_suivi = None

    if dernier_perf:
        dernier_objectif = dernier_perf.objectif

    # Récupère le dernier suivi physique lié à cet objectif
    if dernier_objectif:
        dernier_suivi = SuiviPhysique.objects.filter(
            client=client,
            objectif=dernier_objectif
        ).order_by('-date').first()

    
    return render(request, 'client/client_profile.html', {'client': client,
        'dernier_objectif': dernier_objectif,
        'dernier_suivi': dernier_suivi})
    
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
def tableau_bord(request):
    user = request.user

    

#==================
@login_required
def AnnulerAbon(request,id):
    participation = Participer.objects.filter(
    abonnement_id=id,
    client=request.user,
    est_actif=True  # optionnel : seulement si tu veux ceux qui sont actifs
            ).update(est_actif=False)
 
    return client_dashboard(request)

#=========================================

@login_required
def statistiques_physiques(request):
    # views.py


    suivis = SuiviPhysique.objects.filter(client=request.user).order_by('date')

    # Données pour Chart.js (IMC)
    labels = [s.date.strftime("%Y-%m-%d") for s in suivis]
    imc_data = [s.imc for s in suivis]
    force_data = [s.force_totale_max or 0 for s in suivis]
    fc_data = [s.frequence_cardiaque_repos or 0 for s in suivis]

    context = {
        'labels_json': json.dumps(labels),
        'imc_data_json': json.dumps(imc_data),
        'force_data_json': json.dumps(force_data),
        'fc_data_json': json.dumps(fc_data),
    }
    return render(request, 'fitness/statistiques.html', context)



def mes_objectifs(request):
    # Récupérer toutes les performances du client connecté
    performances = Performance_Objectif.objects.filter(client=request.user)
    return render(request, 'client/objectifs.html', {'performances': performances})

def ajouter_objectif(request):
    return render(request, 'client/ajouter_objectif.html')



@login_required
def update_fitness_info(request, client_id):
    try:
        client = User.objects.get(id_user=client_id)
    except User.DoesNotExist:
        return redirect('error_page')  # Page d'erreur si le client n'existe pas

    # Récupère le dernier objectif du client via Performance_Objectif
    dernier_perf = Performance_Objectif.objects.filter(client=client).order_by('-date_creation').first()
    dernier_objectif = dernier_perf.objectif if dernier_perf and hasattr(dernier_perf, 'objectif') else None

    if request.method == 'POST':
        # Récupérer les données du formulaire
        taille = float(request.POST.get('taille'))
        poids = float(request.POST.get('masse_musculaire'))
        squat_max_kg = float(request.POST.get('squat_max_kg')) if request.POST.get('squat_max_kg') else None
        bench_press_max_kg = float(request.POST.get('bench_press_max_kg')) if request.POST.get('bench_press_max_kg') else None
        frequence_cardiaque_repos = int(request.POST.get('frequence_cardiaque_repos')) if request.POST.get('frequence_cardiaque_repos') else None

        # Créer un nouveau suivi physique lié au dernier objectif
        nouveau_suivi = SuiviPhysique(
            client=client,
            taille_cm=taille,
            poids_kg=poids,
            squat_max_kg=squat_max_kg,
            bench_press_max_kg=bench_press_max_kg,
            frequence_cardiaque_repos=frequence_cardiaque_repos,
            objectif=dernier_objectif  # On lie le suivi au dernier objectif
        )
        nouveau_suivi.save()

        return redirect('client_profile', client_id=client.id_user)

    return redirect('client_profile', client_id=client.id_user) 


#+++++++++++++++++++
 # Importez votre modèle Cours

def details_cours(request, cours_id):
    # Récupère le cours ou renvoie une 404 si non trouvé
    cours = get_object_or_404(CoursLimite, id_cours=cours_id)
    
    # Vous pouvez ajouter ici toute logique supplémentaire
    context = {
        'cours': cours,
        # Ajoutez d'autres variables de contexte si nécessaire
    }
    
    return render(request, 'details_cours.html', context)

#///////////////////////////////////
@require_POST
@csrf_exempt
def voir_notification(request, notification_id):
    # On récupère tous les objets Recevoir correspondant à l'utilisateur et à la notification
    recevoir_qs = Recevoir.objects.filter(
        client=request.user,
        notification__id_notification=notification_id
    )

    if not recevoir_qs.exists():
        return JsonResponse({'status': 'error', 'message': 'Notification non trouvée'}, status=404)

    # Mise à jour en masse
    recevoir_qs.update(vue=True)

    return JsonResponse({'status': 'success'})

#////////////////////////
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages


@login_required
def supprimer_reservation(request, id_cours):
    reservation = get_object_or_404(Reserver, id=id_cours, client=request.user)
    
    reservation.delete()  # Cela déclenchera notre méthode delete() personnalisée
    
    messages.success(request, "Réservation supprimée avec succès")
    return redirect('mes_cours')


#====================
import openai
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

@login_required
def chatbot(request):
    if request.method == 'POST':
        user_message = request.POST.get('message')
        
        # Configuration OpenAI
        openai.api_key = settings.OPENAI_API_KEY
        
        prompt = f"""Tu es un expert en fitness et nutrition. Réponds aux questions en français.
        Questions sur: {user_message}
        Réponse concise et professionnelle:"""
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Tu es un coach sportif et nutritionniste professionnel."},
                {"role": "user", "content": user_message}
            ],
            max_tokens=150,
            temperature=0.7
        )
        
        bot_response = response.choices[0].message['content']
        
        # Sauvegarder la conversation
        ChatMessage.objects.create(
            user=request.user,
            message=user_message,
            response=bot_response,
            is_user=True
        )
        
        return JsonResponse({'response': bot_response})
    
    return render(request, 'client/chat.html')


from django.http import JsonResponse
from .kowldg_base import SPORT_KNOWLEDGE
import openai
import os

def get_local_response(message):
    message_lower = message.lower()
    for category, data in SPORT_KNOWLEDGE.items():
        for question in data["questions"]:
            if question in message_lower:
                return data["reponses"]
    return None

@login_required
def chatbot(request):
    if request.method == 'POST':
        user_message = request.POST.get('message', '').strip()
        
        # 1. Vérifier d'abord la base de connaissances locale
        local_response = get_local_response(user_message)
        if local_response:
            return JsonResponse({'response': local_response, 'source': 'local'})
        
        # 2. Si pas trouvé localement, utiliser OpenAI
        try:
            openai.api_key = os.getenv('OPENAI_API_KEY')
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Tu es un coach sportif expert. Réponds en français de manière concise."},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=150,
                temperature=0.7
            )
            bot_response = response.choices[0].message['content']
            return JsonResponse({'response': bot_response, 'source': 'openai'})
            
        except Exception as e:
            return JsonResponse({'error': str(e)})
    
    return render(request, 'client/chat.html')

#+++++++++++++++++


# def chatbot_view(request):
#     if request.method == 'POST':
#         message = request.POST.get('message')
#         # Logique pour traiter le message et obtenir une réponse
#         response = "Voici ma réponse : " + message
#         return JsonResponse({'response': response})
#     return render(request, 'client/chat.html')
#________________________________________________

import openai
from django.http import JsonResponse


# Configurez votre clé d'API OpenAI
openai.api_key ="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"


@csrf_exempt
def chatbot_view(request):
    if request.method == 'POST':
        user_message = request.POST.get('message')
        bot_response = generate_response(user_message)
        return JsonResponse({'response': bot_response})
    return render(request, 'client/chat.html')


import openai



def generate_response(user_message):
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",  # ou "gpt-4" si activé
            messages=[
                {"role": "system", "content": "Tu es un assistant utile."},
                {"role": "user", "content": user_message}
            ]
        )
        return response.choices[0].message['content']
    
    except openai.RateLimitError:
        return "⚠️ Erreur : quota dépassé ou trop de requêtes. Vérifiez votre compte OpenAI."
    
    except openai.AuthenticationError:
        return "❌ Erreur : clé API invalide ou manquante."
    
    except openai.InvalidRequestError as e:
        return f"❗ Requête invalide : {str(e)}"
    
    except openai.Timeout:
        return "⏱️ Temps de réponse dépassé. Réessayez plus tard."
    
    except openai.APIError as e:
        return f"💥 Erreur de l'API OpenAI : {str(e)}"
    
    except Exception as e:
        return f"❓ Erreur inconnue : {str(e)}"
