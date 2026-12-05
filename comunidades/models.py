from django.db import models


class Comunidad(models.Model):

    PUEBLOS_INDIGENAS = [
        ('kichwa', 'Kichwa'),
        ('otro', 'Otro'),
    ]

    nombre = models.CharField(
        max_length=150,
        unique=True
    )

    pueblo_indigena = models.CharField(
        max_length=100,
        choices=PUEBLOS_INDIGENAS,
        default='kichwa'
    )

    proyecto = models.CharField(
        max_length=150,
        default='GOFOR Curaray'
    )

    federacion = models.CharField(
        max_length=150,
        default='FECONCU y ORPIO'
    )

    provincia = models.CharField(
        max_length=100,
        default='Maynas'
    )

    descripcion = models.TextField(
        blank=True,
        null=True
    )

    activa = models.BooleanField(default=True)

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.nombre
