from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from animals.models import Animal
from likes.models import Like
from users.models import User

# Create your views here.

def main_page_view(request):
    animals = Animal.objects.all().order_by('-id')
    template = 'animal_list.html'
    return render(request, template, {'animals': animals})

@login_required(login_url='login')
def animal_profile_view(request, animal_id):
    animal = Animal.objects.get(id=animal_id)
    animal_location = animal.location
    animal_city = animal_location.city
    animal_country = animal_location.country
    animal_curator = animal.curator
    animal_curator_username = User.objects.get(id=animal_curator.id).username
    animal_activity_level = animal.activity_level
    if animal_activity_level == 1:
        animal_activity_level = 'Low'
    elif animal_activity_level == 2:
        animal_activity_level = 'Medium'
    else:
        animal_activity_level = 'High'
    animal_kids_friendly = animal.kids_friendly
    if animal_kids_friendly:
        animal_kids_friendly = 'Yes'
    else:
        animal_kids_friendly = 'No'
    animal_animals_friendly = animal.animals_friendly
    if animal_animals_friendly:
        animal_animals_friendly = 'Yes'
    template = 'animal_profile.html'
    return render(request, template, {'animal': animal, 'animal_city': animal_city,
                                      'animal_country': animal_country, animal_curator: animal_curator,
                                      'animal_curator_username': animal_curator_username,
                                      'animal_activity_level': animal_activity_level,
                                      'animal_kids_friendly': animal_kids_friendly,
                                      'animal_animals_friendly': animal_animals_friendly})

def calculate_match(user_preferences, animal):
    score = 0
    total = 0

    if user_preferences.preferred_age_min is not None:
        total += 1
        if animal.age >= user_preferences.preferred_age_min:
            score += 1

    if user_preferences.preferred_age_max is not None:
        total += 1
        if animal.age <= user_preferences.preferred_age_max:
            score += 1

    if user_preferences.kids_friendly is not None:
        total += 1
        if animal.kids_friendly == user_preferences.kids_friendly:
            score += 1

    if user_preferences.animals_friendly is not None:
        total += 1
        if animal.animals_friendly == user_preferences.animals_friendly:
            score += 1

    if user_preferences.preferred_activity_level:
        total += 2
        if animal.activity_level == user_preferences.preferred_activity_level:
            score += 2

    if total == 0:
        return 0

    return int((score / total) * 100)


@login_required
def swipe_animals(request):
    user = request.user
    preferences = user.userpreferences
    animals = Animal.objects.exclude(likes__user=user)

    if preferences.preferred_species:
        animals = animals.filter(species=preferences.preferred_species)

    scored_animals = []

    for animal in animals:
        match = calculate_match(preferences, animal)
        scored_animals.append((animal, match))

    scored_animals.sort(key=lambda x: x[1], reverse=True)

    if not scored_animals:
        return render(request, 'no_more_animals.html')

    animal, match_percentage = scored_animals[0]

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'yes':
            Like.objects.get_or_create(
                user=user,
                animal=animal,
                defaults={'liked': True}
            )

        elif action == 'no':
            Like.objects.get_or_create(
                user=user,
                animal=animal,
                defaults={'liked': False}
            )

        return redirect('swipe_animals')

    animal_activity_level = animal.activity_level
    if animal_activity_level == 1:
        animal_activity_level = 'Low'
    elif animal_activity_level == 2:
        animal_activity_level = 'Medium'
    else:
        animal_activity_level = 'High'
    animal_kids_friendly = animal.kids_friendly
    if animal_kids_friendly:
        animal_kids_friendly = 'Yes'
    else:
        animal_kids_friendly = 'No'
    animal_animals_friendly = animal.animals_friendly
    if animal_animals_friendly:
        animal_animals_friendly = 'Yes'
    else:
        animal_animals_friendly = 'No'

    return render(request, 'swipe.html', {
        'animal': animal,
        'match': match_percentage,
        'animal_activity_level': animal_activity_level,
        'animal_kids_friendly': animal_kids_friendly,
        'animal_animals_friendly': animal_animals_friendly
    })

