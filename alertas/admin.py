from django.contrib import admin
from .models import Alerta


@admin.register(Alerta)
class AlertaAdmin(admin.ModelAdmin):

    list_display = (
        'codigo',
        'tipo',
        'comunidad',
        'comunidad_relacionada',
        'fecha_reporte',
        'estado',
        'fuente',
    )

    list_filter = (
        'tipo',
        'estado',
        'fuente',
        'comunidad_relacionada',
    )

    search_fields = (
        'codigo',
        'descripcion',
        'comunidad',
        'comunidad_relacionada__nombre',
    )

    ordering = ('-fecha_creacion',)

