
from django.contrib.auth import login
from django.shortcuts import render, redirect
from django.views import View

from animals.models import Animal, AnimalPhoto
from animals.views import calculate_match
from applications.models import AdoptionApplication
from users.forms import RegisterUser, LoginUser, EditUserForm, RegisterAnimal, UserPreferencesForm
from django.contrib import auth
from .models import User, UserPreferences
from django.contrib.auth.decorators import login_required
from users.tools import *
from animals.tasks import send_adoption_email

def main(request):
    return redirect('login')

# Create your views here.
class Register(View):
    form = RegisterUser
    template = 'register_form.html'

    def get(self, request):
        form = self.form()
        return render(request, self.template, {'form': form})

    def post(self, request):
        form = self.form(request.POST)
        if form.is_valid():
            user = form.save()
            if user.role == 'future_owner':
                login(request, user)
                from .models import UserPreferences
                UserPreferences.objects.create(user=user)
                return redirect('preferences')
            return redirect('login')
        return render(request, self.template, {'form': form})


class Login(View):
    form = LoginUser
    template = 'login_form.html'

    def get (self, request):
        return render(request, self.template, {'form': self.form})

    def post (self, request):
        form = self.form(request.POST)
        if form.is_valid():
            user = auth.authenticate(username=form.cleaned_data['login'], password=form.cleaned_data['password'])
            if user is not None:
                auth.login(request, user)
                return redirect('user_view', user_id=user.id)
            else:
                form.add_error(None, 'Invalid login or password')
        return render(request, self.template, {'form': form})


def logout(request):
        auth.logout(request)
        return redirect('login')

@login_required(login_url='login')
@check_user_role('future_owner', 'curator')
def user_view(request, user_id):
    user = User.objects.get(id=user_id)
    user_role = user.role
    user_location = user.location
    user_city = user_location.city
    user_country = user_location.country
    if user_role == 'future_owner':
        user_preferences = UserPreferences.objects.get(user=user)
        preferred_species = user_preferences.preferred_species.name if user_preferences.preferred_species else None
        preferred_age_min = user_preferences.preferred_age_min
        preferred_age_max = user_preferences.preferred_age_max
        preferred_activity_level = user_preferences.preferred_activity_level
        if preferred_activity_level == 1:
            preferred_activity_level = 'Low'
        elif preferred_activity_level == 2:
            preferred_activity_level = 'Medium'
        elif preferred_activity_level == 3:
            preferred_activity_level = 'High'
        preferred_kids_friendly = user_preferences.kids_friendly
        if preferred_kids_friendly:
            preferred_kids_friendly = 'Yes'
        else:
            preferred_kids_friendly = 'No'
        preferred_animals_friendly = user_preferences.animals_friendly
        if preferred_animals_friendly:
            preferred_animals_friendly = 'Yes'
        else:
            preferred_animals_friendly = 'No'
        context = {'user': user, 'user_role': user_role, 'user_city': user_city, 'user_country': user_country,
                   'preferred_species': preferred_species, 'preferred_age_min': preferred_age_min,
                   'preferred_age_max': preferred_age_max,
                   'preferred_activity_level': preferred_activity_level,
                   'preferred_kids_friendly': preferred_kids_friendly,
                   'preferred_animals_friendly': preferred_animals_friendly}
        template = 'future_owner_profile.html'
    else:
        registered_animals = Animal.objects.filter(curator=user).all()
        context = {'user': user, 'user_role': user_role, 'user_city': user_city, 'user_country': user_country, 'registered_animals': registered_animals}
        template = 'curator_profile.html'
    return render(request, template, context)

@login_required(login_url='login')
def edit_user(request, user_id):
    user = User.objects.get(id=user_id)
    if request.user != user:
        raise PermissionDenied
    template = 'edit_user_profile.html'
    if request.method == 'POST':
        form = EditUserForm(request.POST, instance=user)

        if form.is_valid():
            form.save()
            return redirect('user_view', user_id=user.id)

    else:
        form = EditUserForm(instance=user)

    return render(request, template, {'form': form, 'user': user})

@login_required(login_url='login')
def delete_user(request, user_id):
    user = User.objects.get(id=user_id)
    user.delete()
    return redirect('login')


class CreateAnimalProfile(View):
    form = RegisterAnimal
    template = 'create_animal_profile.html'
    def get(self, request, user_id):
        user = User.objects.get(id=user_id)
        if user.role == 'curator':
            return render(request, self.template, {'form': self.form})
        else:
            return redirect('user_view', user_id=user.id)

    def post(self, request, user_id):
        curator = User.objects.get(id=user_id)
        user = curator
        form = self.form(request.POST)
        if form.is_valid():
            animal = form.save(curator=curator)
            if request.FILES.get('photo'):
                AnimalPhoto.objects.create(animal=animal, photo=request.FILES['photo'])
            return redirect('user_view', user_id=user.id)
        return render(request, self.template, {'form': form, 'curator_id': curator.id})

class UserPreferencesView(View):
    template = 'user_preferences.html'
    def get(self, request):
        preferences, _ = UserPreferences.objects.get_or_create(user=request.user)
        form = UserPreferencesForm(instance=preferences)
        return render(request, self.template, {'form': form})

    def post(self, request):
        preferences, _ = UserPreferences.objects.get_or_create(user=request.user)
        form = UserPreferencesForm(request.POST, instance=preferences)

        if form.is_valid():
            form.save()
            return redirect('user_view', user_id=request.user.id)

        return render(request, self.template, {'form': form})


@login_required(login_url='login')
def edit_user_preferences(request, user_id):
    user = User.objects.get(id=user_id)
    if request.user != user:
        raise PermissionDenied
    preferences = user.userpreferences
    template = 'edit_user_preferences.html'
    if request.method == 'POST':
        form = UserPreferencesForm(request.POST,instance=preferences)

        if form.is_valid():
            form.save()
            return redirect('user_view', user_id=user.id)

    else:
        form = UserPreferencesForm(instance=preferences)

    return render(request, template, {'form': form, 'user': user})

@login_required(login_url='login')
def user_liked_animals(request, user_id):
    user = User.objects.get(id=user_id)
    animals = Animal.objects.filter(likes__user=user, likes__liked=True)
    applied_animal_ids = set(
        AdoptionApplication.objects.filter(user=user)
        .values_list('animal_id', flat=True)
    )
    template = 'user_liked_animals.html'
    return render(request, template, {'user': user, 'animals': animals, 'applied_animal_ids': applied_animal_ids})

@login_required(login_url='login')
def apply_for_adoption(request, animal_id):
    animal = Animal.objects.get(id=animal_id)
    user = request.user
    match_percentage = calculate_match(user.userpreferences, animal)

    application, created = AdoptionApplication.objects.get_or_create(
        user=user,
        animal=animal,
        defaults={'score': match_percentage}
    )

    if created:
        send_adoption_email.delay(user.id, animal.id)

    return redirect('user_liked_animals', user_id=user.id)

@login_required(login_url='login')
def delete_animal(request, animal_id):
    user = request.user
    if user.role == 'curator':
        animal = Animal.objects.get(id=animal_id)
        animal.delete()
        return redirect('user_view', user_id=user.id)
    else:
        raise PermissionDenied
