from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages

def inscription(request):
    if request.user.is_authenticated:
        return redirect('tableau_de_bord')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Bienvenue {user.username} ! Votre compte a été créé avec succès.')
            return redirect('tableau_de_bord')
        else:
            messages.error(request, 'Erreur lors de la création du compte. Veuillez vérifier les informations.')
    else:
        form = UserCreationForm()
    
    return render(request, 'authentification/inscription.html', {'form': form})


def connexion(request):
    if request.user.is_authenticated:
        return redirect('tableau_de_bord')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenue {username} !')
                return redirect('tableau_de_bord')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'authentification/connexion.html', {'form': form})


def deconnexion(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'Vous avez été déconnecté avec succès.')
        return redirect('accueil')
    return redirect('tableau_de_bord')