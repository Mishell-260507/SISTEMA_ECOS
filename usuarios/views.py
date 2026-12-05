from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group
from django.contrib import messages
from django.shortcuts import render, redirect
from .forms import RegistroForm


def registrar_usuario(request):
    if request.user.is_authenticated:
        return redirect('inicio')

    if request.method == 'POST':
        formulario = RegistroForm(request.POST)
        if formulario.is_valid():
            usuario = formulario.save(commit=False)
            usuario.first_name = formulario.cleaned_data['first_name'].strip()
            usuario.last_name = formulario.cleaned_data['last_name'].strip()
            usuario.email = formulario.cleaned_data['email'].strip()
            usuario.save()

            grupo, _ = Group.objects.get_or_create(name='Observadores')
            usuario.groups.add(grupo)

            login(request, usuario)
            messages.success(request, 'Tu cuenta fue creada correctamente.')
            return redirect('inicio')
    else:
        formulario = RegistroForm()

    return render(request, 'usuarios/registro.html', {'formulario': formulario})


def iniciar_sesion(request):
    if request.user.is_authenticated:
        return redirect('inicio')

    if request.method == 'POST':
        formulario = AuthenticationForm(request, data=request.POST)
        if formulario.is_valid():
            login(request, formulario.get_user())
            return redirect(request.GET.get('next') or 'inicio')
    else:
        formulario = AuthenticationForm()

    return render(request, 'usuarios/login.html', {'formulario': formulario})


def cerrar_sesion(request):
    logout(request)
    return redirect('iniciar_sesion')


@login_required
def perfil(request):
    return render(request, 'usuarios/perfil.html')
