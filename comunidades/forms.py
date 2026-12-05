from django import forms
from .models import Comunidad


class ComunidadForm(forms.ModelForm):

    class Meta:
        model = Comunidad

        fields = [
            'nombre',
            'pueblo_indigena',
            'proyecto',
            'federacion',
            'provincia',
            'descripcion',
            'activa',
        ]

        widgets = {
            'nombre': forms.TextInput(attrs={
                'placeholder': 'Nombre de la comunidad'
            }),

            'proyecto': forms.TextInput(attrs={
                'placeholder': 'Nombre del proyecto'
            }),

            'federacion': forms.TextInput(attrs={
                'placeholder': 'Federación correspondiente'
            }),

            'provincia': forms.TextInput(attrs={
                'placeholder': 'Provincia'
            }),

            'descripcion': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Descripción de la comunidad'
            }),
        }