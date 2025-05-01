from django.conf import settings
import stripe
from django.conf import settings
from django.shortcuts import redirect
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.utils import timezone
from apps.users.models import Abonnement, Participer
from django.contrib import messages
from django.http import HttpResponse
from django.urls import reverse
from django.http.response import JsonResponse  # pour répondre en JSON
from django.views.decorators.csrf import csrf_exempt  # pour désactiver la vérification CSRF (temporairement)
from django.views.generic.base import TemplateView  # pour afficher la page d'accueil


class HomePageView(TemplateView):
    template_name = 'home.html'

@csrf_exempt  # pour permettre les requêtes POST sans erreur CSRF
def stripe_config(request):
    if request.method == 'GET':
        stripe_config = {'publicKey': settings.STRIPE_PUBLIC_KEY}
        return JsonResponse(stripe_config)

def checkout(request):
    return render(request, 'abonnement/checkout.html', {
        'STRIPE_PUBLIC_KEY': settings.STRIPE_PUBLIC_KEY
    })

stripe.api_key = settings.STRIPE_SECRET_KEY

@csrf_exempt
def create_checkout_session(request):
    if request.method == 'POST':
        try:
            # Récupérer les informations de session (prix et type d'abonnement)
            prix = request.session.get('prix', 200)  # Défaut à 200 MAD
            type_abonnement = request.session.get('type_abonnement', 'Abonnement')  # Défaut à 'Abonnement'
            
            # Créer une session Stripe Checkout
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'mad',  # Devise
                        'unit_amount': prix * 100,  # Montant en centimes
                        'product_data': {
                            'name': f'Abonnement {type_abonnement}',  # Nom du produit
                        },
                    },
                    'quantity': 1,
                }],
                mode='payment',  # Mode paiement
                success_url=request.build_absolute_uri('/payments/success/'),  # URL de succès
                cancel_url=request.build_absolute_uri('/payments/cancel/'),  # URL d'annulation
            )
            
            return JsonResponse({'id': session.id})  # Retourner l'ID de la session de paiement
        except Exception as e:
            return JsonResponse({'error': str(e)})  # Gérer les erreurs

def success_view(request):
    # Après paiement Stripe réussi
    type_abonnement = request.session.get('type_abonnement')
    duree = request.session.get('duree')
    prix = request.session.get('prix')

    if type_abonnement and duree and prix:
        # Même logique pour trouver le client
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

        # On nettoie la session pour éviter de rejouer
        del request.session['type_abonnement']
        del request.session['duree']
        del request.session['prix']

        messages.success(request, "Paiement réussi et abonnement créé avec succès !")

    else:
        messages.error(request, "Erreur lors de la récupération des informations d'abonnement.")

    return render(request, 'abonnement/success.html')

def cancel(request):
    return render(request, 'abonnement/cancel.html')