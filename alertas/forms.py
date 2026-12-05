from django import forms
from .models import Alerta


class AlertaForm(forms.ModelForm):

    class Meta:
        model = Alerta

        fields = [
            'codigo', 'tipo', 'fecha_reporte', 'fecha_ocurrencia', 'momento_ocurrencia',
            'comunidad_relacionada', 'territorio', 'provincia', 'distrito', 'referencia',
            'latitud', 'longitud',
            'nombre_reportante', 'numero_contacto', 'autoriza_identificacion', 'lengua', 'consentimiento',
            'descripcion', 'personas_afectadas', 'familias_afectadas', 'grupos_afectados',
            'riesgo_para_comunidad', 'recursos_afectados', 'hay_riesgo_sanitario', 'danos_detectados',
            'acciones_tomadas', 'autoridad_consultada', 'requiere_apoyo', 'tipo_apoyo',
            'estado', 'fuente', 'evidencia_documental', 'evidencia_archivo', 'observaciones_comunitarias',
        ]

        labels = {
            'codigo': 'Código único',
            'tipo': 'Tipo de alerta',
            'fecha_reporte': 'Fecha del registro',
            'fecha_ocurrencia': 'Fecha aproximada del incidente',
            'momento_ocurrencia': 'Momento de ocurrencia',
            'comunidad_relacionada': 'Comunidad afectada',
            'territorio': 'Territorio, sector o comunidad',
            'provincia': 'Provincia',
            'distrito': 'Distrito',
            'referencia': 'Referencia del lugar',
            'latitud': 'Latitud',
            'longitud': 'Longitud',
            'nombre_reportante': 'Nombre del reportante',
            'numero_contacto': 'Número de contacto',
            'autoriza_identificacion': 'Autoriza identificar al reportante',
            'lengua': 'Lengua preferida',
            'consentimiento': 'Consentimiento informado',
            'descripcion': 'Descripción detallada',
            'personas_afectadas': 'Personas afectadas',
            'familias_afectadas': 'Familias afectadas',
            'grupos_afectados': 'Grupos afectados',
            'riesgo_para_comunidad': 'Nivel de riesgo',
            'recursos_afectados': 'Recursos o servicios afectados',
            'hay_riesgo_sanitario': 'Existe riesgo sanitario o ambiental',
            'danos_detectados': 'Daños o cambios observados',
            'acciones_tomadas': 'Acciones comunitarias realizadas',
            'autoridad_consultada': 'Autoridad o institución consultada',
            'requiere_apoyo': 'Requiere apoyo urgente',
            'tipo_apoyo': 'Tipo de apoyo solicitado',
            'estado': 'Estado de seguimiento',
            'fuente': 'Fuente de la información',
            'evidencia_documental': 'Expediente o referencia de evidencia',
            'evidencia_archivo': 'Adjunte fotografías, PDF, Word, Excel o archivos relacionados. Máximo recomendado: 10 MB.',
            'observaciones_comunitarias': 'Observaciones adicionales de la comunidad',
        }

        help_texts = {
            'codigo': 'Puede dejarse vacío; el sistema puede generar uno automáticamente.',
            'descripcion': 'Explique qué ocurrió, dónde ocurrió, cuándo comenzó y qué evidencia existe.',
            'latitud': 'Coordenada decimal entre -90 y 90.',
            'longitud': 'Coordenada decimal entre -180 y 180.',
            'numero_contacto': 'Dato opcional y sensible.',
            'grupos_afectados': 'Ingrese una lista separada por comas.',
        }

        widgets = {
            'codigo': forms.TextInput(attrs={'placeholder': 'Ej. ALT-2026-001'}),
            'tipo': forms.Select(),
            'fecha_reporte': forms.DateInput(attrs={'type': 'date'}),
            'fecha_ocurrencia': forms.DateInput(attrs={'type': 'date'}),
            'momento_ocurrencia': forms.Select(),
            'comunidad_relacionada': forms.Select(),
            'territorio': forms.TextInput(attrs={'placeholder': 'Sector, río, quebrada o parcela'}),
            'provincia': forms.TextInput(attrs={'placeholder': 'Provincia'}),
            'distrito': forms.TextInput(attrs={'placeholder': 'Distrito'}),
            'referencia': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Punto visible o lugar cercano'}),
            'latitud': forms.NumberInput(attrs={'step': 'any', 'min': '-90', 'max': '90'}),
            'longitud': forms.NumberInput(attrs={'step': 'any', 'min': '-180', 'max': '180'}),
            'nombre_reportante': forms.TextInput(attrs={'placeholder': 'Nombre, iniciales o seudónimo'}),
            'numero_contacto': forms.TextInput(attrs={'placeholder': '+593 ...'}),
            'lengua': forms.TextInput(attrs={'placeholder': 'Kichwa, Shuar, Español...'}),
            'descripcion': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Describa hechos, lugar, impacto y evidencia disponible...'}),
            'personas_afectadas': forms.NumberInput(attrs={'min': '0'}),
            'familias_afectadas': forms.NumberInput(attrs={'min': '0'}),
            'grupos_afectados': forms.TextInput(attrs={'placeholder': 'Familias, estudiantes, autoridades...'}),
            'riesgo_para_comunidad': forms.Select(),
            'recursos_afectados': forms.Textarea(attrs={'rows': 3}),
            'danos_detectados': forms.Textarea(attrs={'rows': 3}),
            'acciones_tomadas': forms.Textarea(attrs={'rows': 3}),
            'autoridad_consultada': forms.TextInput(attrs={'placeholder': 'Asamblea, federación, gobierno local...'}),
            'tipo_apoyo': forms.Textarea(attrs={'rows': 3}),
            'estado': forms.Select(),
            'fuente': forms.Select(),
            'evidencia_documental': forms.TextInput(attrs={'placeholder': 'Documento, expediente o referencia'}),
            'evidencia_archivo': forms.ClearableFileInput(attrs={'accept': 'image/*,.pdf,.doc,.docx,.xls,.xlsx,.txt'}),
            'observaciones_comunitarias': forms.Textarea(attrs={'rows': 4}),
        }

    def save(self, commit=True):
        alerta = super().save(commit=False)

        if alerta.comunidad_relacionada:
            alerta.comunidad = alerta.comunidad_relacionada.nombre

        if commit:
            alerta.save()

        return alerta

    def clean_grupos_afectados(self):
        valor = self.cleaned_data.get('grupos_afectados')
        if isinstance(valor, list):
            return valor
        if not valor:
            return []
        if isinstance(valor, str):
            return [parte.strip() for parte in valor.split(',') if parte.strip()]
        return []
