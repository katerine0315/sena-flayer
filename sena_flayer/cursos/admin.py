
# cursos/admin.py
from django.contrib import admin
from .models import Curso, Inscripcion


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ('codigo_curso', 'nombre_curso', 'horario', 'intensidad_horaria', 'fecha_limite_inscripcion')
    search_fields = ('codigo_curso', 'nombre_curso')


@admin.register(Inscripcion)
class InscripcionAdmin(admin.ModelAdmin):
    list_display = ('radicado', 'nombre_completo', 'curso', 'tipo_documento', 'numero_documento', 'creado_en')
    search_fields = ('radicado', 'nombre_completo', 'numero_documento')
    list_filter = ('curso', 'tipo_documento')


# ──────────────────────────────────────────────────────────
# robots.txt – agrega esta ruta en sena_flayer/urls.py:
#   from django.views.generic import TemplateView
#   path('robots.txt', TemplateView.as_view(
#       template_name='robots.txt', content_type='text/plain')),
#
# Crea el archivo en cursos/templates/robots.txt con:
# ──────────────────────────────────────────────────────────
# User-agent: *
# Disallow: /inscripcion/
# Disallow: /instructor/
# Disallow: /confirmacion/
# Allow: /

# Register your models here.
