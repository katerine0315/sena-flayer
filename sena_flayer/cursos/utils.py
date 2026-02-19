import io
import qrcode
import requests
import logging
from PIL import Image, ImageDraw, ImageFont
from django.conf import settings

logger = logging.getLogger(__name__)

FLAYER_W, FLAYER_H = 1080, 1920
FONDO_PATH = settings.BASE_DIR / 'cursos' / 'static' / 'cursos' / 'fondo_sena.png'


def _cargar_fuente(size):
    """Intenta cargar una fuente del sistema; cae a la fuente por defecto de Pillow."""
    rutas = [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
        'C:/Windows/Fonts/arialbd.ttf',
    ]
    for ruta in rutas:
        try:
            return ImageFont.truetype(ruta, size)
        except OSError:
            continue
    return ImageFont.load_default()


def generar_flayer(curso, url_formulario: str) -> io.BytesIO:
    """
    Genera el flayer como imagen PNG en memoria y lo retorna como BytesIO.
    """
    # Fondo
    try:
        img = Image.open(FONDO_PATH).convert('RGBA').resize((FLAYER_W, FLAYER_H))
    except FileNotFoundError:
        img = Image.new('RGBA', (FLAYER_W, FLAYER_H), (0, 100, 60, 255))

    # Capa semitransparente para legibilidad del texto
    overlay = Image.new('RGBA', (FLAYER_W, FLAYER_H), (0, 0, 0, 140))
    img = Image.alpha_composite(img, overlay)

    draw = ImageDraw.Draw(img)

    # Fuentes
    f_titulo = _cargar_fuente(72)
    f_subtitulo = _cargar_fuente(52)
    f_normal = _cargar_fuente(44)
    f_pequeña = _cargar_fuente(36)

    blanco = (255, 255, 255, 255)
    amarillo = (255, 210, 0, 255)

    # Encabezado
    draw.text((60, 80), 'SENA', font=f_titulo, fill=amarillo)
    draw.text((60, 170), 'Cursos Complementarios', font=f_subtitulo, fill=blanco)
    draw.line([(60, 250), (FLAYER_W - 60, 250)], fill=amarillo, width=4)

    # Datos del curso
    y = 300
    lineas = [
        ('Curso:', curso.nombre_curso, f_subtitulo, f_normal),
        ('Código:', curso.codigo_curso, f_normal, f_normal),
        ('Horario:', curso.horario, f_normal, f_normal),
        ('Lugar:', curso.sitio_formacion, f_normal, f_normal),
        ('Intensidad:', f'{curso.intensidad_horaria} horas', f_normal, f_normal),
        ('Inscripciones hasta:', str(curso.fecha_limite_inscripcion), f_normal, f_normal),
    ]

    for etiqueta, valor, f_e, f_v in lineas:
        draw.text((60, y), etiqueta, font=f_e, fill=amarillo)
        y += 60
        # Texto largo con salto de línea manual
        palabras = valor.split()
        linea_actual = ''
        for p in palabras:
            prueba = linea_actual + ' ' + p if linea_actual else p
            bbox = draw.textbbox((0, 0), prueba, font=f_v)
            if bbox[2] > FLAYER_W - 120:
                draw.text((80, y), linea_actual, font=f_v, fill=blanco)
                y += 55
                linea_actual = p
            else:
                linea_actual = prueba
        if linea_actual:
            draw.text((80, y), linea_actual, font=f_v, fill=blanco)
            y += 60
        y += 10

    # QR
    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=10, border=2)
    qr.add_data(url_formulario)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color='black', back_color='white').convert('RGBA')
    qr_size = 340
    qr_img = qr_img.resize((qr_size, qr_size))

    qr_x = (FLAYER_W - qr_size) // 2
    qr_y = FLAYER_H - qr_size - 160
    img.paste(qr_img, (qr_x, qr_y))

    draw.text((qr_x - 10, qr_y + qr_size + 10), '¡Escanea para inscribirte!', font=f_pequeña, fill=amarillo)

    # Pie
    draw.line([(60, FLAYER_H - 80), (FLAYER_W - 60, FLAYER_H - 80)], fill=amarillo, width=3)
    draw.text((60, FLAYER_H - 65), 'www.sena.edu.co', font=f_pequeña, fill=blanco)

    buf = io.BytesIO()
    img.convert('RGB').save(buf, format='PNG', dpi=(150, 150))
    buf.seek(0)
    return buf


def enviar_webhook_curso(curso, url_flayer: str, url_formulario: str):
    url = settings.N8N_WEBHOOK_CURSO
    if not url:
        logger.warning('N8N_WEBHOOK_CURSO no configurado.')
        return
    payload = {
        'evento': 'nuevo_curso',
        'nombre_curso': curso.nombre_curso,
        'codigo_curso': curso.codigo_curso,
        'horario': curso.horario,
        'sitio': curso.sitio_formacion,
        'intensidad_horaria': curso.intensidad_horaria,
        'fecha_limite_inscripcion': str(curso.fecha_limite_inscripcion),
        'url_flayer': url_flayer,
        'url_formulario_inscripcion': url_formulario,
    }
    try:
        requests.post(url, json=payload, timeout=10)
    except requests.RequestException as e:
        logger.error(f'Error enviando webhook curso: {e}')


def enviar_webhook_inscripcion(inscripcion):
    url = settings.N8N_WEBHOOK_INSCRIPCION
    if not url:
        logger.warning('N8N_WEBHOOK_INSCRIPCION no configurado.')
        return
    try:
        files = {}
        data = {
            'evento': 'nueva_inscripcion',
            'codigo_curso': inscripcion.curso.codigo_curso,
            'nombre_completo': inscripcion.nombre_completo,
            'tipo_documento': inscripcion.tipo_documento,
            'numero_documento': inscripcion.numero_documento,
            'correo': inscripcion.correo,
            'celular': inscripcion.celular,
            'municipio': inscripcion.municipio,
            'radicado': inscripcion.radicado,
        }
        with open(inscripcion.documento_identidad.path, 'rb') as f:
            files['archivo_documento'] = (inscripcion.documento_identidad.name, f.read())
        if inscripcion.permiso:
            with open(inscripcion.permiso.path, 'rb') as f:
                files['archivo_permiso'] = (inscripcion.permiso.name, f.read())

        requests.post(url, data=data, files=files, timeout=30)
    except requests.RequestException as e:
        logger.error(f'Error enviando webhook inscripcion: {e}')