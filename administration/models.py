from django.db import models
from django.contrib.auth.models import User

class ProfilUtilisateur(models.Model):
    """Extension du modèle User pour ajouter des informations supplémentaires"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil')
    telephone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Téléphone")
    adresse = models.TextField(blank=True, null=True, verbose_name="Adresse")
    photo = models.ImageField(upload_to='profils/', blank=True, null=True, verbose_name="Photo de profil")
    date_embauche = models.DateField(blank=True, null=True, verbose_name="Date d'embauche")
    poste = models.CharField(max_length=100, blank=True, null=True, verbose_name="Poste")
    
    class Meta:
        verbose_name = "Profil Utilisateur"
        verbose_name_plural = "Profils Utilisateurs"
    
    def __str__(self):
        return f"Profil de {self.user.username}"


class JournalActivite(models.Model):
    """Pour suivre les activités des utilisateurs"""
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=255, verbose_name="Action")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    date_action = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Journal d'Activité"
        verbose_name_plural = "Journaux d'Activités"
        ordering = ['-date_action']
    
    def __str__(self):
        return f"{self.utilisateur.username} - {self.action} - {self.date_action}"