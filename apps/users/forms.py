from django import forms

class AbonnementForm(forms.Form):
  
    type_abonnement = forms.CharField(max_length=100)
    dure_abonn = forms.CharField(max_length=100)
    paiement = forms.ChoiceField(choices=[
        ('carte', 'Carte bancaire'),
        ('presentiel', 'Paiement en présentiel')
    ])
from .models import User
from django import forms
from .models import Abonnement

# Formulaire pour AJOUTER un compte (admin peut choisir le rôle)
class UserCreateForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, required=False)
    role = forms.ChoiceField(choices=[('coach', 'Coach'), ('admin', 'Admin')])

    class Meta:
        model = User
        fields = ['login', 'nom', 'date_de_naissance', 'image_profil', 'password', 'role']

    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data['password']:
            user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user

# Formulaire pour MODIFIER un compte (sans modifier le rôle)
class UserUpdateForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, required=False)

    class Meta:
        model = User
        fields = ['login', 'nom', 'date_de_naissance', 'image_profil', 'password']  # pas de role ici

    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data['password']:
            user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user

#Ajouter abonnements
class AbonnementForm(forms.ModelForm):
    class Meta:
        model = Abonnement
        fields = ['nom_abonnement', 'prix', 'type', 'duree']

#marquer absences
from django import forms
from .models import Absence, Seance, User

class AbsenceForm(forms.ModelForm):
    class Meta:
        model = Absence
        fields = ['client', 'seance']  # plus de 'date' ici

    def __init__(self, *args, **kwargs):
        super(AbsenceForm, self).__init__(*args, **kwargs)
        self.fields['client'].queryset = User.objects.filter(role='client')
        self.fields['seance'].queryset = Seance.objects.all()

