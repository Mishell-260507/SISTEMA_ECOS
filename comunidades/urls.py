from django.urls import path
from . import views

urlpatterns = [
    path('', views.listar_comunidades, name='listar_comunidades'),
    path('registrar/', views.registrar_comunidad, name='registrar_comunidad'),
    path('editar/<int:id>/', views.editar_comunidad, name='editar_comunidad'),
    path('<int:id>/estado/', views.cambiar_estado_comunidad, name='cambiar_estado_comunidad'),
]