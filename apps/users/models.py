from django.contrib.auth.models import AbstractUser
from django.db import models

# Définition des rôles possibles
ROLE_CHOICES = [
    ('admin', 'Admin'),
    ('coach', 'Coach'),
    ('user', 'User'),
]

class CustomUser(AbstractUser):  
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')  
