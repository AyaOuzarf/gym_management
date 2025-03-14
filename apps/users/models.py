from django.db import models

class User(models.Model):
    id_user = models.BigAutoField(primary_key=True)
    date_de_naissance = models.DateField()
    login = models.CharField(max_length=255, unique=True)
    nom = models.CharField(max_length=255)
    password = models.CharField(max_length=255)

    class Meta:
        abstract = True  # Permet d'hériter sans créer cette table directement

class Admin(User):
    role = models.CharField(max_length=255)

class Coach(User):
    role = models.CharField(max_length=255)

class Client(User):
    objectif = models.CharField(max_length=255, blank=True, null=True)
    role = models.CharField(max_length=255, blank=True, null=True)

class Equipement(models.Model):
    id_equipement = models.AutoField(primary_key=True)
    date_dachat = models.DateField()
    nom = models.CharField(max_length=255)
    prix = models.FloatField()

class Gerer(models.Model):
    admin = models.ForeignKey(Admin, on_delete=models.CASCADE)
    equipement = models.ForeignKey(Equipement, on_delete=models.CASCADE)

class Message(models.Model):
    id_message = models.AutoField(primary_key=True)
    contenu = models.TextField()
    date = models.DateField()
    objectif = models.CharField(max_length=255)

class Absence(models.Model):
    id_absence = models.AutoField(primary_key=True)
    date = models.DateField()

class Seance(models.Model):
    id_seance = models.AutoField(primary_key=True)
    date = models.DateField()
    objectif = models.CharField(max_length=255)

class Participer(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    seance = models.ForeignKey(Seance, on_delete=models.CASCADE)

class Effectuer(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    seance = models.ForeignKey(Seance, on_delete=models.CASCADE)

class Abonnement(models.Model):
    id_abonnement = models.AutoField(primary_key=True)
    nom_abonnement = models.CharField(max_length=255)
    prix = models.FloatField()
    type = models.CharField(max_length=255)

class Notification(models.Model):
    id_notification = models.AutoField(primary_key=True)
    contenu = models.TextField()
    date = models.DateField()
    source = models.CharField(max_length=255)

class Recevoir(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE)

class CoursLimite(models.Model):
    id_cours = models.AutoField(primary_key=True)
    date = models.DateField()
    list_attendee = models.TextField(blank=True, null=True)
    list_principale = models.TextField(blank=True, null=True)

class Reserver(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    cours = models.ForeignKey(CoursLimite, on_delete=models.CASCADE)
