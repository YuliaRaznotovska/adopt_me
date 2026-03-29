from celery import shared_task

from animals.models import Animal
from users.models import User
from django.core.mail import send_mail
from likes.models import Like
import os


@shared_task
def send_curator_report():
    likes = Like.objects.filter(liked=True).select_related('user', 'animal')

    data = {}

    for like in likes:
        curator = like.animal.curator

        if curator not in data:
            data[curator] = []

        data[curator].append(f"{like.user.username} liked {like.animal.name}")

    for curator, entries in data.items():
        message = "\n".join(entries)

        send_mail(
            subject="Animals liked report",
            message=message,
            from_email=os.getenv('EMAIL_USER'),
            recipient_list=[curator.email],
        )


@shared_task
def send_user_likes():
    likes = Like.objects.filter(liked=True).select_related('animal', 'user')

    data = {}

    for like in likes:
        user = like.user

        if user not in data:
            data[user] = []

        data[user].append(like.animal.name)

    for user, animals in data.items():
        message = "You liked:\n" + "\n".join(animals)

        send_mail(
            subject="Your liked animals",
            message=message,
            from_email=os.getenv('EMAIL_USER'),
            recipient_list=[user.email],
        )


@shared_task
def send_adoption_email(user_id, animal_id):
    user = User.objects.get(id=user_id)
    animal = Animal.objects.get(id=animal_id)
    curator = animal.curator

    subject = f"Adoption request for {animal.name}"

    message = f"""
User {user.username} wants to adopt {animal.name}.

User info:
Email: {user.email}
Phone: {user.phone_number}

Animal:
Name: {animal.name}
Breed: {animal.breed}
Age: {animal.age}
"""

    send_mail(
        subject,
        message,
        os.getenv('EMAIL_USER'),
        [curator.email],
        fail_silently=False,
    )
