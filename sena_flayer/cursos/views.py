import datetime
from django.conf import settings
from django.contrib import messages
from django.core.files.base import ContentFile
from django.http import HttpResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods

from .forms import CursoForm, InscripcionForm
from .models import Curso, Inscripcion
from .utils import generar_flayer, enviar_webhook_curso, enviar_webhook_inscripcion

# ─── Autenticación simple sin django.contrib.auth ────────────────────────────

def login_view(request):
    if request.session.get('instructor_ok'):
        return redirect('instructor')
    error = None
    if request.method == 'POST':
        u = request.POST.get('usuario', '')
        p = request.POST.get('contrasena', '')
        if u == settings.INSTRUCTOR_USER and p == settings.INSTRUCTOR_PASS:
            request.session['instructor_ok'] = True
            return redirect('instructor')
        error = 'Usuario o contraseña incorrectos.'
    return render(request, 'cursos/login.html', {'error': error})


def logout_view(request):
    request.session.flush()
    return redirect('login')


def instructor_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.session.get('instructor_ok'):
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


# ─── Panel del instructor ─────────────────────────────────────────────────────

@instructor_required
def instructor_view(request):
    form = CursoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        curso = form.save()

        url_formulario = f"{settings.BASE_URL}/inscripcion/{curso.codigo_curso}/"
        url_flayer = f"{settings.BASE_URL}/media/flayers/{curso.codigo_curso}.png"

        # Generar flayer
        buf = generar_flayer(curso, url_formulario)
        curso.flayer.save(f'{curso.codigo_curso}.png', ContentFile(buf.read()), save=True)

        # Enviar webhook a N8N
        enviar_webhook_curso(curso, url_flayer, url_formulario)

        messages.success(request, 'Flayer generado correctamente.')
        return redirect('flayer_preview', codigo=curso.codigo_curso)

    return render(request, 'cursos/instructor.html', {'form': form})


@instructor_required
def flayer_preview(request, codigo):
    curso = get_object_or_404(Curso, codigo_curso=codigo)
    url_formulario = f"{settings.BASE_URL}/inscripcion/{curso.codigo_curso}/"
    return render(request, 'cursos/flayer_preview.html', {
        'curso': curso,
        'url_formulario': url_formulario,
    })


@instructor_required
def descargar_flayer(request, codigo):
    curso = get_object_or_404(Curso, codigo_curso=codigo)
    if not curso.flayer:
        raise Http404
    with open(curso.flayer.path, 'rb') as f:
        response = HttpResponse(f.read(), content_type='image/png')
        response['Content-Disposition'] = f'attachment; filename="flayer_{codigo}.png"'
        return response


# ─── Inscripción de aspirantes ────────────────────────────────────────────────

def inscripcion_view(request, codigo):
    curso = get_object_or_404(Curso, codigo_curso=codigo)
    form = InscripcionForm(request.POST or None, request.FILES or None)

    if request.method == 'POST' and form.is_valid():
        ts = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
        radicado = f'{codigo}-{ts}'

        inscripcion = form.save(commit=False)
        inscripcion.curso = curso
        inscripcion.radicado = radicado
        inscripcion.save()

        enviar_webhook_inscripcion(inscripcion)

        return redirect('confirmacion', radicado=radicado)

    return render(request, 'cursos/inscripcion.html', {'curso': curso, 'form': form})


def confirmacion_view(request, radicado):
    inscripcion = get_object_or_404(Inscripcion, radicado=radicado)
    return render(request, 'cursos/confirmacion.html', {'inscripcion': inscripcion})