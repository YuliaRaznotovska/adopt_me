from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, UserPreferences
from django.forms import Form, CharField
from animals.models import Location, Animal, AnimalSpecies


class RegisterUser(UserCreationForm):
    city = forms.CharField(max_length=100)
    country = forms.CharField(max_length=100)
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'role', 'city', 'country', 'password1', 'password2')
    def save(self, commit=True):
        user = super().save(commit=False)

        location, _ = Location.objects.get_or_create(city=self.cleaned_data['city'].title(), country=self.cleaned_data['country'].title())
        user.location = location
        if commit:
            user.save()
        return user

class LoginUser(Form):
    login = CharField(max_length=200)
    password = CharField(max_length=200)

class EditUserForm(forms.ModelForm):
    city = forms.CharField(max_length=100)
    country = forms.CharField(max_length=100)
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone_number', 'location', 'city', 'country')
    def save(self, commit=True):
        user = super().save(commit=False)

        location, _ = Location.objects.get_or_create(city=self.cleaned_data['city'].title(), country=self.cleaned_data['country'].title())
        user.location = location
        if commit:
            user.save()
        return user

class UserPreferencesForm(forms.ModelForm):
    class Meta:
        model = UserPreferences
        fields = ('preferred_species', 'preferred_age_min', 'preferred_age_max', 'kids_friendly', 'animals_friendly', 'preferred_activity_level')


class RegisterAnimal(forms.ModelForm):
    city = forms.CharField(max_length=100)
    country = forms.CharField(max_length=100)
    species_name = forms.CharField(max_length=100)
    class Meta:
        model = Animal
        fields = ('name', 'breed', 'age', 'description', 'kids_friendly', 'animals_friendly', 'activity_level', 'city', 'country', 'species_name')

    def save(self, commit=True, curator=None):
        if not curator:
            raise ValueError("Curator must be provided")

        animal = super().save(commit=False)
        animal.location, _ = Location.objects.get_or_create(
            city=self.cleaned_data['city'].title(),
            country=self.cleaned_data['country'].title()
        )
        animal.species, _ = AnimalSpecies.objects.get_or_create(
            name=self.cleaned_data['species_name'].title()
        )
        animal.curator = curator
        animal.is_adopted = False

        if commit:
            animal.save()
        return animal

