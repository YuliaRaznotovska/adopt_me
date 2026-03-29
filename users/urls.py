from django.urls import path

from . import views
from .views import apply_for_adoption

urlpatterns = [
    path('', views.main, name='main'),
    path('login/', views.Login.as_view(), name='login'),
    path('logout/', views.logout, name='logout'),
    path('register/', views.Register.as_view(), name='register'),
    path('register/preferences/', views.UserPreferencesView.as_view(), name='preferences'),
    path('user/<int:user_id>/', views.user_view, name='user_view'),
    path('user/<int:user_id>/edit/', views.edit_user, name='edit_user'),
    path('user/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    path('user/<int:user_id>/create_animal_profile/', views.CreateAnimalProfile.as_view(), name='create_animal_profile'),
    path('animals/<int:animal_id>/delete/', views.delete_animal, name='delete_animal'),
    path('user/<int:user_id>/edit_user_preferences/', views.edit_user_preferences, name='edit_user_preferences'),
    path('user/<int:user_id>/liked_animals/', views.user_liked_animals, name='user_liked_animals'),
    path('apply/<int:animal_id>/', views.apply_for_adoption, name='apply_for_adoption'),
]