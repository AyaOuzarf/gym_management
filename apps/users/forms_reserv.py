from django import forms

class RéservationForm(forms.Form):
  
    Cours = forms.CharField(max_length=100)
    duree = forms.DateField()
   
