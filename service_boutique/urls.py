from django.urls import path
from . import views

urlpatterns = [
    # Produits
    path('produits/', views.liste_produits, name='liste_produits'),
    path('produits/enregistrer/', views.enregistrer_produit, name='enregistrer_produit'),
    path('produits/modifier/<int:produit_id>/', views.modifier_produit, name='modifier_produit'),
    path('produits/supprimer/<int:produit_id>/', views.supprimer_produit, name='supprimer_produit'),
    
    # Stock
    path('stock/nouveau/', views.nouveau_stock, name='nouveau_stock'),
    path('stock/sortie/', views.sortie_stock, name='sortie_stock'),
    path('stock/niveau/', views.niveau_stock, name='niveau_stock'),
    
    # Ventes
    path('ventes/', views.liste_ventes, name='liste_ventes'),
    path('ventes/detail/<int:vente_id>/', views.detail_vente, name='detail_vente'),
    path('ventes/detail/<int:vente_id>/telecharger/', views.telecharger_vente_pdf, name='telecharger_vente_pdf'),
    path('ventes/detail/<int:vente_id>/envoyer-email/', views.envoyer_vente_email, name='envoyer_vente_email'),
    path('ventes/export/excel/', views.exporter_ventes_excel, name='exporter_ventes_excel'),
    path('ventes/export/pdf/', views.exporter_ventes_pdf, name='exporter_ventes_pdf'),
]