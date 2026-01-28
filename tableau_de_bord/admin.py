from django.contrib import admin
from .models import ConfigurationTableauBord

@admin.register(ConfigurationTableauBord)
class ConfigurationTableauBordAdmin(admin.ModelAdmin):
    list_display = ['nom_boutique', 'devise']