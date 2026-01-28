from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from service_boutique.models import Produit, Stock, Vente
from django.db.models import Sum, Count

@login_required
def tableau_de_bord(request):
    # Statistiques pour les cartes
    total_ventes = Vente.objects.count()
    produits_en_stock = Stock.objects.filter(quantite__gt=0).count()
    
    # Calcul du taux de rebond (exemple fictif - tu peux l'adapter)
    taux_rebond = 53  # Tu peux calculer selon ta logique
    
    context = {
        'total_ventes': total_ventes,
        'produits_en_stock': produits_en_stock,
        'taux_rebond': taux_rebond,
    }
    
    return render(request, 'tableau_de_bord/tableau_de_bord.html', context)