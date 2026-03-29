from django.db import models

# Create your models here.
class Animal(models.Model):
    name = models.CharField(max_length=100)
    species = models.ForeignKey('AnimalSpecies', on_delete=models.CASCADE)
    breed = models.CharField(max_length=100)
    age = models.IntegerField()
    description = models.TextField()
    kids_friendly = models.BooleanField()
    animals_friendly = models.BooleanField()
    ACTIVITY_LEVEL_CHOICES = ((1, 'Low'), (2, 'Medium'), (3, 'High'))
    activity_level = models.IntegerField(choices=ACTIVITY_LEVEL_CHOICES)
    curator = models.ForeignKey('users.User', on_delete=models.CASCADE)
    location = models.ForeignKey('Location', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_adopted = models.BooleanField(default=False)

    def __str__(self):
        return self.name

class Location(models.Model):
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.city}, {self.country}"

class AnimalSpecies(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class AnimalPhoto(models.Model):
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='photos')
    photo = models.ImageField(upload_to='animals/')

