from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.
class User(AbstractUser):
    ROLE_CHOICES = (('future_owner', 'Future Owner'), ('curator', 'Curator'))
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone_number = models.CharField(max_length=20)
    location = models.ForeignKey('animals.Location', on_delete=models.SET_NULL, null=True, blank=True)


class UserPreferences(models.Model):
    user = models.OneToOneField('users.User', on_delete=models.CASCADE)
    preferred_species = models.ForeignKey('animals.AnimalSpecies', on_delete=models.SET_NULL, null=True, blank=True)
    preferred_age_min = models.IntegerField(null=True, blank=True)
    preferred_age_max = models.IntegerField(null=True, blank=True)
    kids_friendly = models.BooleanField(null=True, blank=True)
    animals_friendly = models.BooleanField(null=True, blank=True)
    ACTIVITY_LEVEL_CHOICES = ((1, 'Low'), (2, 'Medium'), (3, 'High'))
    preferred_activity_level = models.IntegerField(choices=ACTIVITY_LEVEL_CHOICES, null=True, blank=True)
