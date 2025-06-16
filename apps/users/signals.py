from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.utils import timezone
from .models import Participer, Reserver, Seance, Performance_Objectif

@receiver(post_save, sender=Participer)
def notify_subscription_paid(sender, instance, created, **kwargs):
    if created:
        user = instance.client
        layer = get_channel_layer()
        group = f'notifications_{user.id_user}'
        message = {
            'title': 'Abonnement Activé',
            'body': f'Votre abonnement "{instance.abonnement.nom_abonnement}" est désormais actif.',
            'timestamp': str(instance.date),
        }
        async_to_sync(layer.group_send)(group, {
            'type': 'send_notification',
            'message': message
        })

@receiver(post_save, sender=Reserver)
def notify_course_main_list(sender, instance, created, **kwargs):
    if created:
        # If user is in main list
        cl = instance.cours
        if instance.client.id_user in cl.get_liste_principale():
            user = instance.client
            layer = get_channel_layer()
            group = f'notifications_{user.id_user}'
            message = {
                'title': 'Inscription Confirmée',
                'body': f'Vous êtes en liste principale pour le cours du {cl.date}.',
                'timestamp': str(timezone.now()),
            }
            async_to_sync(layer.group_send)(group, {
                'type': 'send_notification',
                'message': message
            })

# Scheduled daily reminders:
def send_daily_notifications():
    layer = get_channel_layer()
    today = timezone.localdate()

    # 1. Today's sessions
    seances = Seance.objects.filter(date=today)
    for se in seances:
        for perf in se.seance_effectuees.all():
            user = perf.client
            group = f'notifications_{user.id_user}'
            message = {
                'title': 'Séance Aujourd’hui',
                'body': f'Vous avez une séance "{se.objectif}" aujourd’hui.',
                'timestamp': str(timezone.now()),
            }
            async_to_sync(layer.group_send)(group, {
                'type': 'send_notification',
                'message': message
            })

    # 2. Objective reminders
    performances = Performance_Objectif.objects.filter(est_atteint=False)
    for perf in performances:
        user = perf.client
        group = f'notifications_{user.id_user}'
        message = {
            'title': 'Rappel Objectif',
            'body': f'Votre objectif "{perf.objectif.titre}" n’est pas encore atteint.',
            'timestamp': str(timezone.now()),
        }
        async_to_sync(layer.group_send)(group, {
            'type': 'send_notification',
            'message': message
        })