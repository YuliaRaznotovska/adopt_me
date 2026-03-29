from django.db import models

# Create your models here.
class AdoptionApplication(models.Model):
    user = models.ForeignKey('users.User', on_delete=models.CASCADE)
    animal = models.ForeignKey('animals.Animal', on_delete=models.CASCADE)
    score = models.IntegerField()
    STATUS_CHOICES = (('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ('user', 'animal')
