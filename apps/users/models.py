from django.db import models
from django.core.exceptions import ValidationError
from datetime import datetime  
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin, Group, Permission

# Définition des rôles utilisateur
USER_ROLES = (
    ('admin', 'Admin'),
    ('coach', 'Coach'),
    ('client', 'Client'),
)

#Modele pour les Objectifs
class Objectif(models.Model):
    id_objectif=models.BigAutoField(primary_key=True)
    titre = models.TextField()
    class Meta:
        verbose_name = "Objectif"





class UserManager(BaseUserManager):
    def create_user(self, login, password, role='client', **extra_fields):
        if not login:
            raise ValueError('Le login doit être défini')
        user = self.model(login=login, role=role, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, login, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(login, password, role='admin', **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    id_user = models.BigAutoField(primary_key=True)
    date_de_naissance = models.DateField(
        verbose_name="Date de naissance",
        help_text="Format: JJ/MM/AAAA"
    )
    
    def clean(self):
        if self.date_de_naissance and self.date_de_naissance.year > datetime.now().year - 10:
            raise ValidationError("La date de naissance n'est pas valide")
        
    login = models.CharField(max_length=255, unique=True)
    nom = models.CharField(max_length=255)
    image_profil = models.ImageField(upload_to='profile_images/', blank=True, null=True)  # Champ pour l'image
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    sexe = models.CharField(max_length=50, choices=(('masculin', 'Masculin'), ('feminin', 'Féminin')), blank=True, null=True)
    date_inscription = models.DateField()
    role = models.CharField(max_length=255, choices=USER_ROLES, default='client')
    


    groups = models.ManyToManyField(Group, related_name="custom_user_groups", blank=True)
    user_permissions = models.ManyToManyField(Permission, related_name="custom_user_permissions", blank=True)

    USERNAME_FIELD = 'login'
    REQUIRED_FIELDS = ['nom', 'role']

    objects = UserManager()

    def __str__(self):
        return f"{self.nom} ({self.role})"

    def is_admin(self):
        return self.role == 'admin'

    def is_coach(self):
        return self.role == 'coach'

    def is_client(self):
        return self.role == 'client'

    class Meta:
        verbose_name = "Utilisateur"

#Models de statistique==============================================
class Performance_Objectif(models.Model):
    client = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'client'}, related_name="performance_effectuees")
    objectif = models.ForeignKey(Objectif, on_delete=models.CASCADE, related_name="objectif_client")
    date_creation = models.DateField(auto_now_add=True)
    est_atteint = models.BooleanField(default=False)
    progression = models.FloatField(default=0)  # Ex: 50.0%



# # Modèle pour les équipements===================================================
# class Equipement(models.Model):
#     id_equipement = models.AutoField(primary_key=True)
#     date_dachat = models.DateField()
#     nom = models.CharField(max_length=255)
#     prix = models.FloatField()

#     def __str__(self):
#         return self.nom

#     class Meta:
#         verbose_name = "Équipement"

# # Modèle pour gérer les équipements par les admins
# class Gerer(models.Model):
#     admin = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'admin'}, related_name="gerer_admin")
#     equipement = models.ForeignKey(Equipement, on_delete=models.CASCADE, related_name="gerer_equipement")

#     class Meta:
#         verbose_name = "Gestion d'Équipement"

class Message(models.Model):
    id_message = models.AutoField(primary_key=True)
    contenu = models.TextField()
    date = models.DateField()
    objectif = models.CharField(max_length=255)

    client = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'client'}, related_name="messages_envoyes")

    def _str_(self):
        return f"Message du {self.date} - Objectif: {self.objectif}"



# Modèle des séances
class Seance(models.Model):
    id_seance = models.AutoField(primary_key=True)
    date = models.DateField()
    objectif = models.CharField(max_length=255)

    def __str__(self):
        return f"Séance {self.id_seance} - {self.date}"
    
# Modèle pour les absences
class Absence(models.Model):
    id_absence = models.AutoField(primary_key=True)
    client = models.ForeignKey(
    User,
    on_delete=models.CASCADE,
    limit_choices_to={'role': 'client'},
    related_name="absences",
    null=True,  # rendre temporairement null pour passer la migration
    blank=True
)

    seance = models.ForeignKey(Seance, on_delete=models.CASCADE, related_name="absences")

    def _str_(self):
        return f"Absence {self.id_absence} - {self.client.nom} - {self.seance.date}"
    
    @property
    def date(self):
        return self.seance.date  # pour accéder directement via absence.date


# Modèle pour les abonnements
class Abonnement(models.Model):
    id_abonnement = models.AutoField(primary_key=True)
    nom_abonnement = models.CharField(max_length=255)
    prix = models.FloatField()
    type = models.CharField(max_length=255)
    duree = models.IntegerField(help_text="Durée de l'abonnement en jours") 

    def __str__(self):
        return self.nom_abonnement

    class Meta:
        verbose_name = "Abonnement"



# Participation aux séances
class Participer(models.Model):
    client = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'client'}, related_name="participations")
    abonnement = models.ForeignKey(Abonnement, on_delete=models.CASCADE, related_name="participants")
    date= models.DateTimeField()
    est_actif=models.BooleanField(default=True)
    # @property
    # def jours_restants(self):
    #     if self.abonnement.duree:
    #         ecoule = timezone.now() - self.date
    #         restant = self.abonnement.duree - ecoulem

    #         if restant.total_seconds() <= 0 and self.est_actif:
    #             self.est_actif = False
    #             self.save(update_fields=["est_actif"])  # désactivation automatique

    #         return max(restant.days, 0)
    #     return 0

# Effectuer une séance
class Effectuer(models.Model):
    client = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'client'}, related_name="seances_effectuees")
    seance = models.ForeignKey(Seance, on_delete=models.CASCADE, related_name="seance_clients")


# Modèle pour les notifications
class Notification(models.Model):
    id_notification = models.AutoField(primary_key=True)
    contenu = models.TextField()
    date = models.DateField()
    source = models.CharField(max_length=255)

    def __str__(self):
        return f"Notification {self.id_notification}"

# Réception des notifications par les clients
class Recevoir(models.Model):
    client = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'client'}, 
        related_name="notifications_reçues"
    )
    notification = models.ForeignKey(
        Notification, 
        on_delete=models.CASCADE, 
        related_name="notifications_envoyées"
    )
    vue = models.BooleanField(default=False)  # ✅ Ajout pour suivi

    def __str__(self):
        return f"Notification {self.notification.id_notification} pour {self.client.username}"

# Cours à nombre de places limité
class CoursLimite(models.Model):
    nom=models.CharField(max_length=255,null=True)
    id_cours = models.AutoField(primary_key=True)
    date = models.DateField()
    list_attendee = models.TextField(blank=True, null=True)
    list_principale = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Cours {self.id_cours} - {self.date}"
    
    def add_to_liste_principale(self, user_id):
        #"""Ajoute un utilisateur à la liste principale"""
        current = (self.list_principale or '').split(',')
        if str(user_id) not in current:
            current.append(str(user_id))
            self.list_principale = ','.join(filter(None, current))
            self.save()
    
    def add_to_liste_attente(self, user_id):
        """Ajoute un utilisateur à la liste d'attente"""
        current = (self.list_attendee or '').split(',')
        if str(user_id) not in current:
            current.append(str(user_id))
            self.list_attendee = ','.join(filter(None, current))
            self.save()
    
    def get_liste_principale(self):
        """Retourne les IDs de la liste principale"""
        return [int(id) for id in (self.list_principale or '').split(',') if id]
    
    def get_liste_attente(self):
        """Retourne les IDs de la liste d'attente"""
        return [int(id) for id in (self.list_attendee or '').split(',') if id]


    class Meta:
        verbose_name = "Cours Limité"

# Réservations de cours
class Reserver(models.Model):
    client = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'client'}, related_name="reservations")
    cours = models.ForeignKey(CoursLimite, on_delete=models.CASCADE, related_name="cours_reserves")
#=================


class SuiviPhysique(models.Model):
    client = models.ForeignKey(
    User, on_delete=models.CASCADE, limit_choices_to={'role': 'client'}, related_name='suivis_physiques')
    date = models.DateField(default=timezone.now)

    poids_kg = models.FloatField()
    taille_cm = models.FloatField(help_text="Taille en centimètres")
    squat_max_kg = models.FloatField(blank=True, null=True)
    bench_press_max_kg = models.FloatField(blank=True, null=True)
    frequence_cardiaque_repos = models.IntegerField(blank=True, null=True)

    objectif = models.ForeignKey(Objectif, on_delete=models.SET_NULL, blank=True, null=True)

    class Meta:
        verbose_name = "Suivi Physique"
        ordering = ['-date']

    def __str__(self):
        return f"Suivi du {self.date} - {self.client.nom}"

    @property
    def imc(self):
        """Indice de Masse Corporelle (IMC)"""
        if self.taille_cm > 0:
            taille_m = self.taille_cm / 100
            return round(self.poids_kg / (taille_m ** 2), 2)
        return None

    @property
    def force_totale_max(self):
        """Somme des charges max (Squat + Bench Press)"""
        total = 0
        if self.squat_max_kg:
            total += self.squat_max_kg
        if self.bench_press_max_kg:
            total += self.bench_press_max_kg
        return total if total > 0 else None
#========================
from django.db import models

class ChatMessage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    response = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_user = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username}: {self.message[:50]}"


#FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFf
class Programme(models.Model):
    objectif = models.ForeignKey(Objectif, on_delete=models.CASCADE, related_name="programmes")
    coach = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'coach'})
    description = models.TextField()  # Infos générales
    repas_par_jour = models.IntegerField()
    plan_nutrition = models.TextField()  # Texte ou HTML simple

    def _str_(self):
        return f"Programme pour {self.objectif.titre} - Coach: {self.coach.nom}"

    

class PrivateMessage(models.Model):
    sender = models.ForeignKey(User, related_name='sent_messages', on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name='received_messages', on_delete=models.CASCADE)
    subject = models.CharField(max_length=255)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def _str_(self):
        return f"{self.sender} ➜ {self.receiver} : {self.subject}"