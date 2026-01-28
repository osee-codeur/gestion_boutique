from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Produit, Stock, Vente
from .forms import ProduitForm, StockForm, VenteForm
from django.db.models import Q
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from datetime import datetime
from django.core.mail import EmailMessage
from django.conf import settings
from io import BytesIO

# ========== GESTION DES PRODUITS ==========

@login_required
def liste_produits(request):
    search_query = request.GET.get('search', '')
    
    if search_query:
        produits = Produit.objects.filter(
            Q(nom__icontains=search_query) | Q(description__icontains=search_query)
        )
    else:
        produits = Produit.objects.all()
    
    context = {
        'produits': produits,
        'search_query': search_query,
    }
    return render(request, 'service_boutique/liste_produits.html', context)


@login_required
def enregistrer_produit(request):
    if request.method == 'POST':
        form = ProduitForm(request.POST)
        if form.is_valid():
            produit = form.save()
            # Créer automatiquement un stock à 0 pour le nouveau produit
            Stock.objects.create(produit=produit, quantite=0)
            messages.success(request, f'Le produit "{produit.nom}" a été enregistré avec succès !')
            return redirect('liste_produits')
        else:
            messages.error(request, 'Erreur lors de l\'enregistrement du produit.')
    else:
        form = ProduitForm()
    
    return render(request, 'service_boutique/enregistrer_produit.html', {'form': form})


# ========== GESTION DU STOCK ==========

@login_required
def nouveau_stock(request):
    if request.method == 'POST':
        form = StockForm(request.POST)
        if form.is_valid():
            produit = form.cleaned_data['produit']
            quantite_ajoutee = form.cleaned_data['quantite']
            
            # Vérifier si le stock existe déjà
            stock, created = Stock.objects.get_or_create(produit=produit)
            stock.quantite += quantite_ajoutee
            stock.save()
            
            messages.success(request, f'{quantite_ajoutee} unités ajoutées au stock de "{produit.nom}".')
            return redirect('niveau_stock')
        else:
            messages.error(request, 'Erreur lors de l\'ajout du stock.')
    else:
        form = StockForm()
    
    return render(request, 'service_boutique/nouveau_stock.html', {'form': form})


@login_required
def sortie_stock(request):
    if request.method == 'POST':
        form = VenteForm(request.POST)
        if form.is_valid():
            try:
                vente = form.save(commit=False)
                vente.prix_unitaire = vente.produit.prix_unitaire
                vente.utilisateur = request.user
                vente.save()
                messages.success(request, f'Vente de {vente.quantite} {vente.produit.nom} enregistrée !')
                return redirect('niveau_stock')
            except ValueError as e:
                messages.error(request, str(e))
        else:
            messages.error(request, 'Erreur lors de la sortie de stock.')
    else:
        form = VenteForm()
    
    # Récupérer les produits avec leur stock pour affichage
    produits_stock = []
    for produit in Produit.objects.all():
        stock = Stock.objects.filter(produit=produit).first()
        produits_stock.append({
            'produit': produit,
            'quantite': stock.quantite if stock else 0
        })
    
    context = {
        'form': form,
        'produits_stock': produits_stock,
    }
    return render(request, 'service_boutique/sortie_stock.html', context)


@login_required
def niveau_stock(request):
    search_query = request.GET.get('search', '')
    
    if search_query:
        stocks = Stock.objects.filter(produit__nom__icontains=search_query)
    else:
        stocks = Stock.objects.all()
    
    context = {
        'stocks': stocks,
        'search_query': search_query,
    }
    return render(request, 'service_boutique/niveau_stock.html', context)


# ========== GESTION DES VENTES ==========

@login_required
def liste_ventes(request):
    from django.db.models import Sum
    
    ventes = Vente.objects.all().select_related('produit', 'utilisateur')
    
    # Filtres par date
    date_filter = request.GET.get('date', '')
    mois_filter = request.GET.get('mois', '')
    annee_filter = request.GET.get('annee', '')
    
    if date_filter:
        ventes = ventes.filter(date_vente__date=date_filter)
    
    if mois_filter and annee_filter:
        ventes = ventes.filter(date_vente__month=mois_filter, date_vente__year=annee_filter)
    elif annee_filter:
        ventes = ventes.filter(date_vente__year=annee_filter)
    
    # Calculer le total
    total_montant = ventes.aggregate(Sum('total'))['total__sum'] or 0
    
    context = {
        'ventes': ventes,
        'date_filter': date_filter,
        'mois_filter': mois_filter,
        'annee_filter': annee_filter,
        'total_montant': total_montant,
    }
    return render(request, 'service_boutique/liste_ventes.html', context)


@login_required
def exporter_ventes_excel(request):
    """Exporter les ventes en Excel"""
    # Récupérer les filtres
    date_filter = request.GET.get('date', '')
    mois_filter = request.GET.get('mois', '')
    annee_filter = request.GET.get('annee', '')
    
    ventes = Vente.objects.all().select_related('produit', 'utilisateur')
    
    if date_filter:
        ventes = ventes.filter(date_vente__date=date_filter)
    if mois_filter and annee_filter:
        ventes = ventes.filter(date_vente__month=mois_filter, date_vente__year=annee_filter)
    elif annee_filter:
        ventes = ventes.filter(date_vente__year=annee_filter)
    
    # Créer le classeur Excel
    wb = Workbook()
    ws = wb.active
    ws.title = "Ventes"
    
    # Style pour l'en-tête
    header_fill = PatternFill(start_color="3498db", end_color="3498db", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=12)
    
    # En-têtes
    headers = ['Date', 'Produit', 'Prix unitaire', 'Quantité', 'Total', 'Vendeur']
    ws.append(headers)
    
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Données
    total_montant = 0
    for vente in ventes:
        ws.append([
            vente.date_vente.strftime('%d/%m/%Y %H:%M'),
            vente.produit.nom,
            f"{vente.prix_unitaire} FCFA",
            vente.quantite,
            f"{vente.total} FCFA",
            vente.utilisateur.username if vente.utilisateur else "Admin"
        ])
        total_montant += vente.total
    
    # Ligne de total
    total_row = ws.max_row + 1
    ws.append(['', '', 'TOTAL', ventes.count(), f"{total_montant} FCFA", ''])
    
    for cell in ws[total_row]:
        cell.font = Font(bold=True, size=12)
        cell.fill = PatternFill(start_color="ecf0f1", end_color="ecf0f1", fill_type="solid")
    
    # Ajuster la largeur des colonnes
    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 30
    ws.column_dimensions['C'].width = 15
    ws.column_dimensions['D'].width = 12
    ws.column_dimensions['E'].width = 15
    ws.column_dimensions['F'].width = 15
    
    # Créer la réponse HTTP
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=ventes_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    
    wb.save(response)
    return response


@login_required
def exporter_ventes_pdf(request):
    """Exporter les ventes en PDF"""
    # Récupérer les filtres
    date_filter = request.GET.get('date', '')
    mois_filter = request.GET.get('mois', '')
    annee_filter = request.GET.get('annee', '')
    
    ventes = Vente.objects.all().select_related('produit', 'utilisateur')
    
    if date_filter:
        ventes = ventes.filter(date_vente__date=date_filter)
    if mois_filter and annee_filter:
        ventes = ventes.filter(date_vente__month=mois_filter, date_vente__year=annee_filter)
    elif annee_filter:
        ventes = ventes.filter(date_vente__year=annee_filter)
    
    # Créer la réponse HTTP
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename=ventes_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    
    # Créer le document PDF
    doc = SimpleDocTemplate(response, pagesize=landscape(A4))
    elements = []
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Titre
    title = Paragraph("<b>Liste des Ventes - M-Shop</b>", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 0.3*inch))
    
    # Données du tableau
    data = [['Date', 'Produit', 'Prix unitaire', 'Quantité', 'Total', 'Vendeur']]
    
    total_montant = 0
    for vente in ventes:
        data.append([
            vente.date_vente.strftime('%d/%m/%Y %H:%M'),
            vente.produit.nom,
            f"{vente.prix_unitaire} FCFA",
            str(vente.quantite),
            f"{vente.total} FCFA",
            vente.utilisateur.username if vente.utilisateur else "Admin"
        ])
        total_montant += vente.total
    
    # Ligne de total
    data.append(['', '', 'TOTAL', str(ventes.count()), f"{total_montant} FCFA", ''])
    
    # Créer le tableau
    table = Table(data, colWidths=[1.3*inch, 2*inch, 1.2*inch, 0.8*inch, 1.2*inch, 1*inch])
    
    # Style du tableau
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#ecf0f1')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    
    elements.append(table)
    
    # Générer le PDF
    doc.build(elements)
    return response




@login_required
def modifier_produit(request, produit_id):
    """Modifier un produit existant"""
    produit = get_object_or_404(Produit, id=produit_id)
    
    if request.method == 'POST':
        form = ProduitForm(request.POST, instance=produit)
        if form.is_valid():
            form.save()
            messages.success(request, f'Le produit "{produit.nom}" a été mis à jour avec succès !')
            return redirect('liste_produits')
        else:
            messages.error(request, 'Erreur lors de la modification du produit.')
    else:
        form = ProduitForm(instance=produit)
    
    context = {
        'form': form,
        'produit': produit,
        'mode': 'modification'
    }
    return render(request, 'service_boutique/modifier_produit.html', context)


@login_required
def supprimer_produit(request, produit_id):
    """Supprimer un produit"""
    produit = get_object_or_404(Produit, id=produit_id)
    
    if request.method == 'POST':
        nom_produit = produit.nom
        produit.delete()
        messages.success(request, f'Produit "{nom_produit}" supprimé avec succès.')
        return redirect('liste_produits')
    
    return redirect('liste_produits')


@login_required
def detail_vente(request, vente_id):
    """Afficher les détails d'une vente"""
    vente = get_object_or_404(Vente, id=vente_id)
    
    context = {
        'vente': vente,
    }
    return render(request, 'service_boutique/detail_vente.html', context)

@login_required
def telecharger_vente_pdf(request, vente_id):
    """Télécharger le PDF d'une vente spécifique"""
    vente = get_object_or_404(Vente, id=vente_id)
    
    # Créer la réponse HTTP
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename=vente_{vente.id}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    
    # Créer le document PDF
    doc = SimpleDocTemplate(response, pagesize=A4)
    elements = []
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Titre
    title_style = styles['Title']
    title = Paragraph(f"<b>Facture de Vente #{vente.id}</b>", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.3*inch))
    
    # Informations générales
    info_text = f"""
    <b>Date :</b> {vente.date_vente.strftime('%d/%m/%Y à %H:%M')}<br/>
    <b>Vendeur :</b> {vente.utilisateur.username if vente.utilisateur else 'Admin'}<br/>
    <b>Numéro de vente :</b> #{vente.id}
    """
    elements.append(Paragraph(info_text, styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Détails du produit
    elements.append(Paragraph("<b>Détails du produit</b>", styles['Heading2']))
    elements.append(Spacer(1, 0.1*inch))
    
    product_info = f"""
    <b>Produit :</b> {vente.produit.nom}<br/>
    """
    if vente.produit.description:
        product_info += f"<b>Description :</b> {vente.produit.description}<br/>"
    
    elements.append(Paragraph(product_info, styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Tableau financier
    elements.append(Paragraph("<b>Détails financiers</b>", styles['Heading2']))
    elements.append(Spacer(1, 0.1*inch))
    
    data = [
        ['Description', 'Montant'],
        ['Prix unitaire', f'{vente.prix_unitaire} FCFA'],
        ['Quantité', str(vente.quantite)],
        ['', ''],
        ['TOTAL', f'{vente.total} FCFA']
    ]
    
    table = Table(data, colWidths=[3*inch, 2*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#ecf0f1')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 14),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.HexColor('#27ae60')),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    
    elements.append(table)
    elements.append(Spacer(1, 0.5*inch))
    
    # Footer
    footer_text = f"""
    <i>Document généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}</i><br/>
    <b>M-Shop - Gestion de boutique</b>
    """
    elements.append(Paragraph(footer_text, styles['Normal']))
    
    # Générer le PDF
    doc.build(elements)
    return response


@login_required
def envoyer_vente_email(request, vente_id):
    """Envoyer la facture par email"""
    vente = get_object_or_404(Vente, id=vente_id)
    
    if request.method == 'POST':
        email_destinataire = request.POST.get('email')
        
        if not email_destinataire:
            messages.error(request, 'Veuillez fournir une adresse email.')
            return redirect('detail_vente', vente_id=vente_id)
        
        # Créer le PDF en mémoire
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()
        
        # Même contenu que pour le téléchargement
        title = Paragraph(f"<b>Facture de Vente #{vente.id}</b>", styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))
        
        info_text = f"""
        <b>Date :</b> {vente.date_vente.strftime('%d/%m/%Y à %H:%M')}<br/>
        <b>Vendeur :</b> {vente.utilisateur.username if vente.utilisateur else 'Admin'}<br/>
        <b>Numéro de vente :</b> #{vente.id}
        """
        elements.append(Paragraph(info_text, styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        elements.append(Paragraph("<b>Détails du produit</b>", styles['Heading2']))
        elements.append(Spacer(1, 0.1*inch))
        
        product_info = f"<b>Produit :</b> {vente.produit.nom}<br/>"
        if vente.produit.description:
            product_info += f"<b>Description :</b> {vente.produit.description}<br/>"
        
        elements.append(Paragraph(product_info, styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        elements.append(Paragraph("<b>Détails financiers</b>", styles['Heading2']))
        elements.append(Spacer(1, 0.1*inch))
        
        data = [
            ['Description', 'Montant'],
            ['Prix unitaire', f'{vente.prix_unitaire} FCFA'],
            ['Quantité', str(vente.quantite)],
            ['', ''],
            ['TOTAL', f'{vente.total} FCFA']
        ]
        
        table = Table(data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        elements.append(table)
        
        doc.build(elements)
        pdf = buffer.getvalue()
        buffer.close()
        
        # Créer l'email
        subject = f'Facture de vente #{vente.id} - M-Shop'
        message = f"""
        Bonjour,

        Veuillez trouver ci-joint la facture de vente #{vente.id}.

        Détails de la vente :
        - Produit : {vente.produit.nom}
        - Quantité : {vente.quantite}
        - Total : {vente.total} FCFA
        - Date : {vente.date_vente.strftime('%d/%m/%Y à %H:%M')}

        Cordialement,
        L'équipe M-Shop
        """
        
        email = EmailMessage(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email_destinataire],
        )
        
        email.attach(f'facture_vente_{vente.id}.pdf', pdf, 'application/pdf')
        
        try:
            email.send()
            messages.success(request, f'Email envoyé avec succès à {email_destinataire}')
        except Exception as e:
            messages.error(request, f'Erreur lors de l\'envoi de l\'email : {str(e)}')
        
        return redirect('detail_vente', vente_id=vente_id)
    
    return redirect('detail_vente', vente_id=vente_id)