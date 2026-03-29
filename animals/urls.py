from django.urls import path

from . import views

urlpatterns = [
    path('', views.main_page_view, name='main'),
    path('animal/<int:animal_id>/', views.animal_profile_view, name='animal_profile'),
    path('swipe/', views.swipe_animals, name='swipe_animals'),
    
]