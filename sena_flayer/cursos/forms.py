from django import forms
from .models import Curso, Inscripcion

ALLOWED_FILE_TYPES = ['image/jpeg', 'image/png', 'application/pdf']
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB


class CursoForm(forms.ModelForm):
    class Meta:
        model = Curso
        fields = ['nombre_curso', 'codigo_curso', 'horario',
                  'sitio_formacion', 'intensidad_horaria', 'fecha_limite_inscripcion']
        widgets = {
            'fecha_limite_inscripcion': forms.DateInput(attrs={'type': 'date'}),
            'nombre_curso': forms.TextInput(attrs={'placeholder': 'Ej: Ofimática Básica'}),
            'codigo_curso': forms.TextInput(attrs={'placeholder': 'Ej: 12345678'}),
            'horario': forms.TextInput(attrs={'placeholder': 'Ej: Lunes y Miércoles 6:00pm – 9:00pm'}),
            'sitio_formacion': forms.TextInput(attrs={'placeholder': 'Ej: SENA Regional Boyacá'}),
            'intensidad_horaria': forms.NumberInput(attrs={'min': 1}),
        }


def validar_archivo(archivo):
    if archivo.size > MAX_FILE_SIZE:
        raise forms.ValidationError('El archivo no puede superar 5MB.')
    if hasattr(archivo, 'content_type') and archivo.content_type not in ALLOWED_FILE_TYPES:
        raise forms.ValidationError('Solo se permiten imágenes JPG, PNG o PDF.')
    return archivo


class InscripcionForm(forms.ModelForm):
    autoriza_tratamiento = forms.BooleanField(
        required=True,
        label='Autorizo el tratamiento de mis datos personales según la Ley 1581 de 2012.'
    )

    class Meta:
        model = Inscripcion
        fields = ['nombre_completo', 'tipo_documento', 'numero_documento',
                  'correo', 'celular', 'municipio',
                  'documento_identidad', 'permiso', 'autoriza_tratamiento']
        widgets = {
            'nombre_completo': forms.TextInput(attrs={'placeholder': 'Nombre completo'}),
            'numero_documento': forms.TextInput(attrs={'placeholder': 'Número de documento'}),
            'correo': forms.EmailInput(attrs={'placeholder': 'correo@ejemplo.com'}),
            'celular': forms.TextInput(attrs={'placeholder': '30012345677'}),
            'municipio': forms.TextInput(attrs={'placeholder': 'Municipio de residencia'}),
        }

    def clean_documento_identidad(self):
        return validar_archivo(self.cleaned_data['documento_identidad'])

    def clean_permiso(self):
        permiso = self.cleaned_data.get('permiso')
        if permiso:
            return validar_archivo(permiso)
        return permiso