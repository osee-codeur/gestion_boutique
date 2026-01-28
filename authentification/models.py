from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

# Création automatique du profil utilisateur lors de l'inscription
@receiver(post_save, sender=User)
def creer_profil_utilisateur(sender, instance, created, **kwargs):
    """Signal pour créer automatiquement un profil quand un utilisateur est créé"""
    if created:
        from administration.models import ProfilUtilisateur
        ProfilUtilisateur.objects.create(user=instance)

@receiver(post_save, sender=User)
def sauvegarder_profil_utilisateur(sender, instance, **kwargs):
    """Signal pour sauvegarder le profil quand l'utilisateur est sauvegardé"""
    from administration.models import ProfilUtilisateur
    if hasattr(instance, 'profil'):
        instance.profil.save()