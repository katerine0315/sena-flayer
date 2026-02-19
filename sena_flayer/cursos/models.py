from django.db import models


class Curso(models.Model):
    nombre_curso = models.CharField(max_length=200)
    codigo_curso = models.CharField(max_length=50, unique=True)
    horario = models.CharField(max_length=200)
    sitio_formacion = models.CharField(max_length=200)
    intensidad_horaria = models.PositiveIntegerField(help_text='Número de horas')
    fecha_limite_inscripcion = models.DateField()
    flayer = models.ImageField(upload_to='flayers/', blank=True, null=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.codigo_curso} – {self.nombre_curso}'


class Inscripcion(models.Model):
    TIPO_DOC = [
        ('CC', 'Cédula de Ciudadanía'),
        ('TI', 'Tarjeta de Identidad'),
        ('CE', 'Cédula de Extranjería'),
        ('PPT', 'Permiso de Protección Temporal'),
    ]

    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name='inscripciones')
    nombre_completo = models.CharField(max_length=200)
    tipo_documento = models.CharField(max_length=3, choices=TIPO_DOC)
    numero_documento = models.CharField(max_length=20)
    correo = models.EmailField()
    celular = models.CharField(max_length=15)
    municipio = models.CharField(max_length=100)
    documento_identidad = models.FileField(upload_to='uploads/documentos/')
    permiso = models.FileField(upload_to='uploads/permisos/', blank=True, null=True)
    radicado = models.CharField(max_length=60, unique=True)
    autoriza_tratamiento = models.BooleanField(default=False)
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.radicado} – {self.nombre_completo}'