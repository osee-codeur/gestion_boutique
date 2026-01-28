from django.urls import path
from . import views

urlpatterns = [
    # Gestion des utilisateurs (Admin uniquement)
    path('utilisateurs/', views.liste_utilisateurs, name='liste_utilisateurs'),
    path('utilisateurs/ajouter/', views.ajouter_utilisateur, name='ajouter_utilisateur'),
    
    # Gestion du profil personnel
    path('profil/', views.mon_profil, name='mon_profil'),
    path('profil/modifier/', views.modifier_profil, name='modifier_profil'),
    path('profil/supprimer-photo/', views.supprimer_photo_profil, name='supprimer_photo_profil'),
]