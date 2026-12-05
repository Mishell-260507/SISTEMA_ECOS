from django.db import models


class Alerta(models.Model):

    TIPOS_ALERTA = [
        ('mineria', 'Minería ilegal'),
        ('tala', 'Tala ilegal'),
        ('contaminacion', 'Contaminación de agua'),
        ('invasion', 'Invasión territorial'),
        ('otro', 'Otro'),
    ]

    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('revision', 'En revisión'),
        ('verificada', 'Verificada'),
        ('atendida', 'Atendida'),
        ('descartada', 'Descartada'),
    ]

    FUENTES = [
        ('manual', 'Registro manual'),
        ('kobo', 'KoboToolbox'),
    ]

    COMUNIDADES = [
        ('Santa María', 'Santa María'),
        ('Nueva Yarina', 'Nueva Yarina'),
        ('Nuevo Bellavista', 'Nuevo Bellavista'),
        ('Nuevo Libertad', 'Nuevo Libertad'),
        ('Quechua de San Fernando', 'Quechua de San Fernando'),
        ('Nuevo Defensor', 'Nuevo Defensor'),
        ('otra', 'Otra comunidad'),
    ]

    NIVEL_RIESGO = [
        ('bajo', 'Bajo'),
        ('moderado', 'Moderado'),
        ('alto', 'Alto'),
        ('critico', 'Crítico')
    ]

    MOMENTO = [
        ('hoy', 'Hoy'),
        ('reciente', 'Últimos 7 días'),
        ('mes', 'Último mes'),
        ('historico', 'Más de un mes'),
        ('en_curso', 'Sigue ocurriendo')
    ]

    codigo = models.CharField(max_length=20, unique=True)
    tipo = models.CharField(max_length=30, choices=TIPOS_ALERTA)
    fecha_reporte = models.DateField()
    comunidad = models.CharField(max_length=150, choices=COMUNIDADES)
    
    comunidad_relacionada = models.ForeignKey(
    'comunidades.Comunidad',
    on_delete=models.PROTECT,
    null=True,
    blank=True,
    related_name='alertas'
    )

    descripcion = models.TextField()

    latitud = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        null=True,
        blank=True
    )

    longitud = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        null=True,
        blank=True
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='pendiente'
    )

    fuente = models.CharField(
        max_length=20,
        choices=FUENTES,
        default='manual'
    )

    id_externo = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    datos_adicionales = models.JSONField(default=dict, blank=True)

    territorio = models.CharField(max_length=200, blank=True)
    provincia = models.CharField(max_length=100, blank=True)
    distrito = models.CharField(max_length=100, blank=True)
    referencia = models.TextField(blank=True)
    fecha_ocurrencia = models.DateField(null=True, blank=True)
    momento_ocurrencia = models.CharField(max_length=20, choices=MOMENTO, blank=True)

    nombre_reportante = models.CharField(max_length=150, blank=True)
    numero_contacto = models.CharField(max_length=30, blank=True)
    autoriza_identificacion = models.BooleanField(default=False)
    lengua = models.CharField(max_length=50, blank=True)
    consentimiento = models.BooleanField(default=False)

    personas_afectadas = models.PositiveIntegerField(null=True, blank=True)
    familias_afectadas = models.PositiveIntegerField(null=True, blank=True)
    grupos_afectados = models.JSONField(default=list, blank=True)
    riesgo_para_comunidad = models.CharField(max_length=20, choices=NIVEL_RIESGO, blank=True)
    recursos_afectados = models.TextField(blank=True)
    hay_riesgo_sanitario = models.BooleanField(default=False)
    danos_detectados = models.TextField(blank=True)

    acciones_tomadas = models.TextField(blank=True)
    autoridad_consultada = models.CharField(max_length=200, blank=True)
    requiere_apoyo = models.BooleanField(default=False)
    tipo_apoyo = models.TextField(blank=True)

    evidencia_documental = models.CharField(max_length=255, blank=True)
    evidencia_archivo = models.FileField(upload_to='evidencias/alertas/%Y/%m/', blank=True, null=True)
    observaciones_comunitarias = models.TextField(blank=True)

    def __str__(self):
        return self.codigo

