from django.contrib import admin
from .models import Comunidad


@admin.register(Comunidad)
class ComunidadAdmin(admin.ModelAdmin):

    list_display = (
        'nombre',
        'pueblo_indigena',
        'proyecto',
        'provincia',
        'activa',
    )

    list_filter = (
        'pueblo_indigena',
        'proyecto',
        'activa',
    )

    search_fields = (
        'nombre',
        'proyecto',
        'provincia',
    )
