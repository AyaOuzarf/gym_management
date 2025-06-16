from django import forms
from .models import SuiviPhysique

class SuiviPhysiqueForm(forms.ModelForm):
    class Meta:
        model = SuiviPhysique
        fields = [
            'poids_kg', 'taille_cm',
            'squat_max_kg', 'bench_press_max_kg', 'frequence_cardiaque_repos', 'objectif'
        ]
