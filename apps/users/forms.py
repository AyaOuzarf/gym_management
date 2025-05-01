from django import forms

class AbonnementForm(forms.Form):
  
    type_abonnement = forms.CharField(max_length=100)
    duree = forms.CharField(max_length=100)
    paiement = forms.ChoiceField(choices=[
        ('carte', 'Carte bancaire'),
        ('presentiel', 'Paiement en présentiel')
    ])
