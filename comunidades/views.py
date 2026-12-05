from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from .models import Comunidad
from .forms import ComunidadForm
from django.contrib.auth.decorators import login_required
from usuarios.decorators import gestor_requerido


@login_required
def listar_comunidades(request):

    comunidades = Comunidad.objects.all().order_by('nombre')

    busqueda = request.GET.get('buscar', '').strip()
    estado = request.GET.get('estado', '')

    if busqueda:
        comunidades = comunidades.filter(
            Q(nombre__icontains=busqueda) |
            Q(proyecto__icontains=busqueda) |
            Q(federacion__icontains=busqueda) |
            Q(provincia__icontains=busqueda)
        )

    if estado == 'activas':
        comunidades = comunidades.filter(activa=True)
    elif estado == 'inactivas':
        comunidades = comunidades.filter(activa=False)

    contexto = {
        'comunidades': comunidades,
        'total_comunidades': comunidades.count(),
        'busqueda': busqueda,
        'estado_seleccionado': estado,
    }

    return render(
        request,
        'comunidades/listar_comunidades.html',
        contexto
    )


@login_required
@gestor_requerido
def registrar_comunidad(request):

    if request.method == 'POST':
        formulario = ComunidadForm(request.POST)

        if formulario.is_valid():
            formulario.save()

            messages.success(
                request,
                '¡La comunidad se registró correctamente!'
            )

            return redirect('listar_comunidades')

        else:
            messages.error(
                request,
                'No se pudo registrar. Revisa los datos ingresados.'
            )

    else:
        formulario = ComunidadForm()

    return render(
        request,
        'comunidades/registrar_comunidad.html',
        {'formulario': formulario}
    )

@gestor_requerido
@login_required
def editar_comunidad(request, id):

    comunidad = Comunidad.objects.get(id=id)

    if request.method == 'POST':
        formulario = ComunidadForm(
            request.POST,
            instance=comunidad
        )

        if formulario.is_valid():
            formulario.save()

            messages.success(
                request,
                '¡Los datos de la comunidad se actualizaron correctamente!'
            )

            return redirect('listar_comunidades')

    else:
        formulario = ComunidadForm(instance=comunidad)

    return render(
        request,
        'comunidades/editar_comunidad.html',
        {
            'formulario': formulario,
            'comunidad': comunidad,
        }
    )

@gestor_requerido
@login_required
def cambiar_estado_comunidad(request, id):
    comunidad = get_object_or_404(Comunidad, id=id)

    if request.method == 'POST':
        comunidad.activa = not comunidad.activa
        comunidad.save(update_fields=['activa'])

        estado = 'activada' if comunidad.activa else 'desactivada'
        messages.success(request, f'La comunidad fue {estado} correctamente.')

    return redirect('listar_comunidades')