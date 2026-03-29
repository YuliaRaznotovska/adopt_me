from django.db import models

# Create your models here.
class Like(models.Model):
    animal = models.ForeignKey('animals.Animal', on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey('users.User', on_delete=models.CASCADE)
    liked = models.BooleanField()

    class Meta:
        unique_together = ('animal', 'user')

