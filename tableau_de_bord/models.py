from django.db import models

# Pas de modèle spécifique pour le tableau de bord
# Le tableau de bord affiche seulement des données des autres applications

# Mais on peut créer un modèle pour stocker des paramètres de configuration
class ConfigurationTableauBord(models.Model):
    nom_boutique = models.CharField(max_length=200, default="M-Shop", verbose_name="Nom de la boutique")
    slogan = models.CharField(max_length=255, blank=True, null=True, verbose_name="Slogan")
    logo = models.ImageField(upload_to='config/', blank=True, null=True, verbose_name="Logo")
    devise = models.CharField(max_length=10, default="FCFA", verbose_name="Devise")
    
    class Meta:
        verbose_name = "Configuration du Tableau de Bord"
        verbose_name_plural = "Configurations du Tableau de Bord"
    
    def __str__(self):
        return self.nom_boutique