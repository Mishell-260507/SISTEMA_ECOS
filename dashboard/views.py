from django.shortcuts import render
from django.db.models import Count
from alertas.models import Alerta
from django.contrib.auth.decorators import login_required


@login_required
def inicio(request):

    # Estadísticas generales
    total_alertas = Alerta.objects.count()

    pendientes = Alerta.objects.filter(
        estado='pendiente'
    ).count()

    en_revision = Alerta.objects.filter(
        estado='revision'
    ).count()

    atendidas = Alerta.objects.filter(
        estado='atendida'
    ).count()

    verificadas = Alerta.objects.filter(
        estado='verificada'
    ).count()

    descartadas = Alerta.objects.filter(
        estado='descartada'
    ).count()

    con_ubicacion = Alerta.objects.filter(
        latitud__isnull=False,
        longitud__isnull=False
    ).count()

    manuales = Alerta.objects.filter(fuente='manual').count()
    kobo = Alerta.objects.filter(fuente='kobo').count()

    # Alertas agrupadas por tipo
    alertas_por_tipo = (
        Alerta.objects
        .values('tipo')
        .annotate(total=Count('id'))
        .order_by('-total')
    )

    # Alertas agrupadas por comunidad
    alertas_por_comunidad = (
        Alerta.objects
        .values('comunidad')
        .annotate(total=Count('id'))
        .order_by('-total')
    )

    # Últimas cinco alertas
    ultimas_alertas = Alerta.objects.order_by(
        '-fecha_creacion'
    )[:5]

    contexto = {
        'total_alertas': total_alertas,
        'pendientes': pendientes,
        'en_revision': en_revision,
        'atendidas': atendidas,
        'verificadas': verificadas,
        'descartadas': descartadas,
        'con_ubicacion': con_ubicacion,
        'manuales': manuales,
        'kobo': kobo,
        'alertas_por_tipo': alertas_por_tipo,
        'alertas_por_comunidad': alertas_por_comunidad,
        'ultimas_alertas': ultimas_alertas,
    }

    return render(request, 'dashboard/inicio.html', contexto)


@login_required
def mapa(request):
    estado = request.GET.get('estado', '')
    tipo = request.GET.get('tipo', '')

    alertas = Alerta.objects.exclude(
        latitud__isnull=True
    ).exclude(
        longitud__isnull=True
    ).select_related('comunidad_relacionada').order_by('-fecha_creacion')

    if estado:
        alertas = alertas.filter(estado=estado)

    if tipo:
        alertas = alertas.filter(tipo=tipo)

    marcadores = []
    for alerta in alertas:
        comunidad = (
            alerta.comunidad_relacionada.nombre
            if alerta.comunidad_relacionada
            else alerta.comunidad
        )
        marcadores.append({
            'codigo': alerta.codigo,
            'tipo': alerta.get_tipo_display(),
            'estado': alerta.get_estado_display(),
            'comunidad': comunidad,
            'descripcion': alerta.descripcion,
            'latitud': float(alerta.latitud),
            'longitud': float(alerta.longitud),
        })

    contexto = {
        'marcadores': marcadores,
        'estados': Alerta.ESTADOS,
        'tipos': Alerta.TIPOS_ALERTA,
        'estado_seleccionado': estado,
        'tipo_seleccionado': tipo,
    }

    return render(request, 'dashboard/mapa.html', contexto)