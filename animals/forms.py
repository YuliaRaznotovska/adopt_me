from django import forms
from .models import AnimalPhoto

class AnimalPhotoForm(forms.ModelForm):
    class Meta:
        model = AnimalPhoto
        fields = ['photo']