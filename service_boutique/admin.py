from django.contrib import admin
from .models import Produit, Stock, Vente

@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = ['nom', 'prix_unitaire', 'date_creation']
    search_fields = ['nom', 'description']
    list_filter = ['date_creation']

@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ['produit', 'quantite', 'date_mise_a_jour']
    search_fields = ['produit__nom']
    list_filter = ['date_mise_a_jour']

@admin.register(Vente)
class VenteAdmin(admin.ModelAdmin):
    list_display = ['produit', 'quantite', 'total', 'date_vente', 'utilisateur']
    search_fields = ['produit__nom', 'utilisateur__username']
    list_filter = ['date_vente']
    readonly_fields = ['total']