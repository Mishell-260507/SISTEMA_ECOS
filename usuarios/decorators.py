from django.contrib.auth.decorators import user_passes_test


def puede_gestionar(user):
    return user.is_authenticated and (
        user.is_superuser
        or user.groups.filter(name__in=['Administradores', 'Técnicos']).exists()
    )


gestor_requerido = user_passes_test(
    puede_gestionar,
    login_url='iniciar_sesion'
)
