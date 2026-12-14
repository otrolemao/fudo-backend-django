"""
Modelos del catálogo Fudo REST (Hito 4 - TI3041).

Relación 1:N:
    CategoriaMenu (padre) 1 ──── N Plato (hijo, FK CASCADE, related_name='platos')
    InfoRestaurante es un modelo INDEPENDIENTE (singleton conceptual: una sola fila).
"""

from django.db import models


class CategoriaMenu(models.Model):
    """Categoría que agrupa platos y alimenta la barra de filtros del front."""

    nombre = models.CharField(
        'nombre',
        max_length=100,
        unique=True,
    )
    icono = models.CharField(
        'ícono',
        max_length=10,
        blank=True,
        default='',
        help_text='Emoji o carácter corto que se muestra en el botón (ej. 🍔).',
    )
    orden = models.PositiveIntegerField(
        'orden',
        default=0,
        help_text='Orden ascendente en la barra de filtros del front.',
    )
    activa = models.BooleanField(
        'activa',
        default=True,
        help_text='Si se desactiva, no se lista en /api/categorias/.',
    )

    class Meta:
        verbose_name = 'categoría de menú'
        verbose_name_plural = 'categorías de menú'
        # El front ordena en cliente, pero el orden del servidor debe ser estable.
        ordering = ['orden', 'nombre']

    def __str__(self):
        return self.nombre


class Plato(models.Model):
    """Plato de la carta. Hijo de CategoriaMenu (1:N)."""

    codigo = models.CharField(
        'código',
        max_length=30,
        unique=True,
        help_text='Identificador legible del plato (ej. PLT-SMASH-01). No se usa como lookup de URL.',
    )
    nombre = models.CharField('nombre', max_length=120)
    descripcion = models.TextField('descripción', blank=True)
    precio = models.DecimalField(
        'precio (CLP)',
        max_digits=10,
        decimal_places=2,
        help_text='Precio en pesos chilenos. Debe ser mayor que cero.',
    )
    imagen = models.ImageField(
        'imagen',
        upload_to='platos/',
        blank=True,
        null=True,
        help_text='Opcional. Requiere Pillow instalado.',
    )
    disponible = models.BooleanField(
        'disponible',
        default=True,
        help_text='Controla la etiqueta AGOTADO y el switch de cocina.',
    )
    es_vegano = models.BooleanField('es vegano', default=False)
    categoria = models.ForeignKey(
        CategoriaMenu,
        verbose_name='categoría',
        on_delete=models.CASCADE,
        related_name='platos',
    )

    class Meta:
        verbose_name = 'plato'
        verbose_name_plural = 'platos'
        ordering = ['id']

    def __str__(self):
        return f'{self.codigo} — {self.nombre}'


class InfoRestaurante(models.Model):
    """Configuración global del local. Modelo independiente (una sola fila)."""

    nombre_fantasia = models.CharField('nombre de fantasía', max_length=120)
    direccion = models.CharField('dirección', max_length=255)
    telefono_reservas = models.CharField('teléfono de reservas', max_length=30)
    horario_atencion = models.CharField('horario de atención', max_length=120)
    logo = models.ImageField(
        'logo',
        upload_to='logos/',
        blank=True,
        null=True,
        help_text='Opcional. Si está vacío, el front muestra un ícono de respaldo.',
    )
    abierto_ahora = models.BooleanField(
        'abierto ahora',
        default=True,
        help_text='Bandera manual del badge ABIERTO AHORA / LOCAL CERRADO.',
    )

    class Meta:
        verbose_name = 'información del restaurante'
        verbose_name_plural = 'información del restaurante'

    def __str__(self):
        return self.nombre_fantasia
