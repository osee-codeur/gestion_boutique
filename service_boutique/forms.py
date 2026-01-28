from django import forms
from .models import Produit, Stock, Vente

class ProduitForm(forms.ModelForm):
    class Meta:
        model = Produit
        fields = ['nom', 'prix_unitaire', 'description']
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom du produit'
            }),
            'prix_unitaire': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Prix unitaire en FCFA',
                'step': '0.01'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Description du produit (optionnel)',
                'rows': 4
            }),
        }
        labels = {
            'nom': 'Nom du produit',
            'prix_unitaire': 'Prix unitaire (FCFA)',
            'description': 'Description',
        }


class StockForm(forms.ModelForm):
    class Meta:
        model = Stock
        fields = ['produit', 'quantite']
        widgets = {
            'produit': forms.Select(attrs={
                'class': 'form-control',
            }),
            'quantite': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Quantité à ajouter',
                'min': '1'
            }),
        }
        labels = {
            'produit': 'Sélectionner le produit',
            'quantite': 'Quantité à ajouter',
        }


class VenteForm(forms.ModelForm):
    class Meta:
        model = Vente
        fields = ['produit', 'quantite']
        widgets = {
            'produit': forms.Select(attrs={
                'class': 'form-control',
            }),
            'quantite': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Quantité vendue',
                'min': '1'
            }),
        }
        labels = {
            'produit': 'Sélectionner le produit',
            'quantite': 'Quantité à sortir',
        }