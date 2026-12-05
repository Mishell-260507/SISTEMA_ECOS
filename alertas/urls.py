from django.urls import path
from . import views

urlpatterns = [
    path('registrar/', views.registrar_alerta, name='registrar_alerta'),
    path('lista/', views.listar_alertas, name='listar_alertas'),
    path('editar/<int:id>/', views.editar_alerta, name='editar_alerta'),
    path('eliminar/<int:id>/', views.eliminar_alerta, name='eliminar_alerta'),
    path('importar/', views.importar_alertas, name='importar_alertas'),
    path('exportar/<str:formato>/', views.exportar_alertas, name='exportar_alertas'),
    path('plantilla-kobo/', views.descargar_plantilla_kobo, name='plantilla_kobo'),
]