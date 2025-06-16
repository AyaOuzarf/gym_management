from django.core.management.base import BaseCommand
from signals import send_daily_notifications

class Command(BaseCommand):
    help = 'Envoie les notifications journalières aux clients'

    def handle(self, *args, **options):
        send_daily_notifications()
        self.stdout.write(self.style.SUCCESS('Notifications journalières envoyées.'))