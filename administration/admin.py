from django.contrib import admin
from .models import ProfilUtilisateur, JournalActivite

@admin.register(ProfilUtilisateur)
class ProfilUtilisateurAdmin(admin.ModelAdmin):
    list_display = ['user', 'telephone', 'poste', 'date_embauche']
    search_fields = ['user__username', 'user__email', 'telephone']
    list_filter = ['date_embauche', 'poste']

@admin.register(JournalActivite)
class JournalActiviteAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'action', 'date_action']
    search_fields = ['utilisateur__username', 'action', 'description']
    list_filter = ['date_action']
    readonly_fields = ['date_action']