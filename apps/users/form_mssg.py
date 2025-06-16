# apps/users/forms.py

from django import forms
from .models import PrivateMessage

class MessageForm(forms.ModelForm):
    class Meta:
        model = PrivateMessage
        fields = ['subject', 'content']  # ✅ 'content' au lieu de 'body'
