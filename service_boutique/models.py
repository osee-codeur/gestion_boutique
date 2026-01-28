from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Produit(models.Model):
    nom = models.CharField(max_length=200, verbose_name="Nom du produit")
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix unitaire")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Produit"
        verbose_name_plural = "Produits"
        ordering = ['nom']
    
    def __str__(self):
        return self.nom
    
    def get_stock_actuel(self):
        """Retourne la quantité en stock du produit"""
        stock = self.stock_set.first()
        return stock.quantite if stock else 0


class Stock(models.Model):
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE, related_name='stock_set')
    quantite = models.IntegerField(default=0, verbose_name="Quantité")
    date_mise_a_jour = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Stock"
        verbose_name_plural = "Stocks"
    
    def __str__(self):
        return f"{self.produit.nom} - {self.quantite} unités"


class Vente(models.Model):
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.IntegerField(verbose_name="Quantité vendue")
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    date_vente = models.DateTimeField(default=timezone.now)
    utilisateur = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        verbose_name = "Vente"
        verbose_name_plural = "Ventes"
        ordering = ['-date_vente']
    
    def save(self, *args, **kwargs):
        # Calculer le total automatiquement
        self.total = self.quantite * self.prix_unitaire
        
        # Mettre à jour le stock
        if self.pk is None:  # Nouvelle vente
            stock = Stock.objects.get(produit=self.produit)
            if stock.quantite >= self.quantite:
                stock.quantite -= self.quantite
                stock.save()
            else:
                raise ValueError(f"Stock insuffisant ! Stock disponible: {stock.quantite}")
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Vente de {self.quantite} {self.produit.nom} - {self.total} FCFA"