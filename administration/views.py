from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.models import User
from .models import ProfilUtilisateur
from .forms import UtilisateurForm, ProfilUtilisateurForm

# Vérifier si l'utilisateur est admin
def est_admin(user):
    return user.is_staff or user.is_superuser

# ========== GESTION DES UTILISATEURS ==========

@login_required
@user_passes_test(est_admin)
def liste_utilisateurs(request):
    """Afficher la liste de tous les utilisateurs"""
    utilisateurs = User.objects.all().select_related('profil')
    context = {
        'utilisateurs': utilisateurs,
    }
    return render(request, 'administration/liste_utilisateurs.html', context)


@login_required
@user_passes_test(est_admin)
def ajouter_utilisateur(request):
    """Ajouter un nouvel utilisateur"""
    if request.method == 'POST':
        user_form = UtilisateurForm(request.POST)
        profil_form = ProfilUtilisateurForm(request.POST, request.FILES)
        
        if user_form.is_valid() and profil_form.is_valid():
            # Créer l'utilisateur
            user = user_form.save(commit=False)
            user.set_password(user_form.cleaned_data['password'])
            user.save()
            
            # Créer le profil
            profil = profil_form.save(commit=False)
            profil.user = user
            profil.save()
            
            messages.success(request, f'L\'utilisateur {user.username} a été créé avec succès !')
            return redirect('liste_utilisateurs')
        else:
            messages.error(request, 'Erreur lors de la création de l\'utilisateur.')
    else:
        user_form = UtilisateurForm()
        profil_form = ProfilUtilisateurForm()
    
    context = {
        'user_form': user_form,
        'profil_form': profil_form,
    }
    return render(request, 'administration/ajouter_utilisateur.html', context)


# ========== GESTION DU PROFIL PERSONNEL ==========

@login_required
def mon_profil(request):
    """Afficher et modifier le profil de l'utilisateur connecté"""
    profil, created = ProfilUtilisateur.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        profil_form = ProfilUtilisateurForm(request.POST, request.FILES, instance=profil)
        
        if profil_form.is_valid():
            profil_form.save()
            messages.success(request, 'Votre profil a été mis à jour avec succès !')
            return redirect('mon_profil')
        else:
            messages.error(request, 'Erreur lors de la mise à jour du profil.')
    else:
        profil_form = ProfilUtilisateurForm(instance=profil)
    
    context = {
        'profil': profil,
        'profil_form': profil_form,
    }
    return render(request, 'administration/mon_profil.html', context)


@login_required
def modifier_profil(request):
    """Modifier le profil de l'utilisateur connecté"""
    return mon_profil(request)


@login_required
def supprimer_photo_profil(request):
    """Supprimer la photo de profil"""
    if request.method == 'POST':
        profil = get_object_or_404(ProfilUtilisateur, user=request.user)
        if profil.photo:
            profil.photo.delete()
            messages.success(request, 'Photo de profil supprimée avec succès !')
        else:
            messages.warning(request, 'Aucune photo de profil à supprimer.')
        return redirect('mon_profil')
    return redirect('mon_profil')