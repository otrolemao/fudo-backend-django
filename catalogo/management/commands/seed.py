"""
Comando de management: python manage.py seed

Puebla la base de datos de Fudo REST con datos realistas para la demo del
Hito 4, de forma IDEMPOTENTE (se puede correr N veces sin duplicar).

- 1 InfoRestaurante (singleton).
- 3 CategoriaMenu activas.
- 8 Plato con imagen, precio CLP y categoría.

Imágenes: intenta descargarlas de Unsplash con urllib (stdlib). Si no hay
internet, la URL falla o el archivo no es una imagen válida, genera un
placeholder JPEG con Pillow (color sólido + nombre del plato). Si el archivo
ya existe en media/, no se vuelve a descargar (segunda corrida rápida).

Para forzar la regeneración de imágenes: borra los archivos de media/platos/
y media/logos/ y vuelve a correr el comando.
"""

import os
import textwrap
from decimal import Decimal
from io import BytesIO
from urllib.error import URLError
from urllib.request import Request, urlopen

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFont

from catalogo.models import CategoriaMenu, InfoRestaurante, Plato

# ---------------------------------------------------------------------------
# Datos de la demo
# ---------------------------------------------------------------------------

CATEGORIAS = [
    {'nombre': 'Burgers Artesanales', 'icono': '🍔', 'orden': 1},
    {'nombre': 'Pizzas', 'icono': '🍕', 'orden': 2},
    {'nombre': 'Bebidas', 'icono': '🥤', 'orden': 3},
]

INFO_RESTAURANTE = {
    'nombre_fantasia': 'Fudo Bistro & Taproom',
    'direccion': 'Av. Providencia 1420, Santiago',
    'telefono_reservas': '+56 9 8765 4321',
    'horario_atencion': 'Lun - Sáb: 12:30 a 23:30 hrs',
    'abierto_ahora': True,
}

# color base para el placeholder (se usa solo si la descarga falla)
COLOR_BURGER = (127, 29, 29)
COLOR_PIZZA = (154, 52, 18)
COLOR_BEBIDA = (12, 74, 110)
COLOR_LOGO = (17, 24, 39)

PLATOS = [
    # --- Burgers (3) ---
    {
        'codigo': 'PLT-SMASH-01',
        'nombre': 'Doble Bacon Smash Burger',
        'descripcion': 'Doble medallón de 110 g, cheddar americano, tocino ahumado crocante y salsa Fudo en pan brioche artesanal.',
        'precio': Decimal('8990.00'),
        'categoria': 'Burgers Artesanales',
        'disponible': True,
        'es_vegano': False,
        'archivo': 'smash_burger.jpg',
        'url': 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=1200&q=80&fm=jpg',
        'color': COLOR_BURGER,
    },
    {
        'codigo': 'PLT-CRISPY-02',
        'nombre': 'Crispy Avocado Chicken',
        'descripcion': 'Pollo crujiente, palta hass laminada, mayo de cilantro y lechuga fresca en pan de papa.',
        'precio': Decimal('8490.00'),
        'categoria': 'Burgers Artesanales',
        'disponible': True,
        'es_vegano': False,
        'archivo': 'crispy_avocado.jpg',
        'url': 'https://images.unsplash.com/photo-1550547660-d9450f859349?w=1200&q=80&fm=jpg',
        'color': COLOR_BURGER,
    },
    {
        'codigo': 'PLT-VEGGIE-03',
        'nombre': 'Veggie Beyond Burger',
        'descripcion': 'Medallón vegetal a la parrilla, queso vegano, tomate asado y rúcula en pan integral.',
        'precio': Decimal('7990.00'),
        'categoria': 'Burgers Artesanales',
        'disponible': True,
        'es_vegano': True,
        'archivo': 'veggie_burger.jpg',
        'url': 'https://images.unsplash.com/photo-1520072959219-c595dc870360?w=1200&q=80&fm=jpg',
        'color': COLOR_BURGER,
    },
    # --- Pizzas (3) ---
    {
        'codigo': 'PLT-PIZZA-MARG-01',
        'nombre': 'Pizza Margherita Napolitana',
        'descripcion': 'Masa madre fermentada 48 h, pomodoro San Marzano, mozzarella fior di latte y albahaca fresca.',
        'precio': Decimal('9990.00'),
        'categoria': 'Pizzas',
        'disponible': True,
        'es_vegano': False,
        'archivo': 'pizza_margherita.jpg',
        'url': 'https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=1200&q=80&fm=jpg',
        'color': COLOR_PIZZA,
    },
    {
        'codigo': 'PLT-PIZZA-PEP-02',
        'nombre': 'Pizza Pepperoni Fudo',
        'descripcion': 'Pepperoni artesanal, mozzarella, orégano y un hilo de miel de ají para el contraste dulce.',
        'precio': Decimal('10990.00'),
        'categoria': 'Pizzas',
        'disponible': False,  # AGOTADO: permite ver el badge en la demo
        'es_vegano': False,
        'archivo': 'pizza_pepperoni.jpg',
        'url': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=1200&q=80&fm=jpg',
        'color': COLOR_PIZZA,
    },
    {
        'codigo': 'PLT-PIZZA-VEG-03',
        'nombre': 'Pizza Vegana de Champiñones',
        'descripcion': 'Champiñones salteados, queso vegano de castañas, cebolla morada y tomillo fresco.',
        'precio': Decimal('10490.00'),
        'categoria': 'Pizzas',
        'disponible': True,
        'es_vegano': True,
        'archivo': 'pizza_vegana.jpg',
        'url': 'https://images.unsplash.com/photo-1513104890138-7c749659a591?w=1200&q=80&fm=jpg',
        'color': COLOR_PIZZA,
    },
    # --- Bebidas (2) ---
    {
        'codigo': 'PLT-LIMONADA-01',
        'nombre': 'Limonada de Menta y Jengibre',
        'descripcion': 'Limón sutil, menta fresca, jengibre y un toque de syrup de azúcar. Servida bien fría.',
        'precio': Decimal('3490.00'),
        'categoria': 'Bebidas',
        'disponible': True,
        'es_vegano': True,
        'archivo': 'limonada_menta.jpg',
        'url': 'https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?w=1200&q=80&fm=jpg',
        'color': COLOR_BEBIDA,
    },
    {
        'codigo': 'PLT-IPA-02',
        'nombre': 'Cerveza IPA Artesanal',
        'descripcion': 'IPA local de 500 ml, notas cítricas y amargor medio. Ideal con las burgers de la casa.',
        'precio': Decimal('4990.00'),
        'categoria': 'Bebidas',
        'disponible': True,
        'es_vegano': False,
        'archivo': 'cerveza_ipa.jpg',
        'url': 'https://images.unsplash.com/photo-1518176258769-f227c798150e?w=1200&q=80&fm=jpg',
        'color': COLOR_BEBIDA,
    },
]

LOGO = {
    'archivo': 'fudo_logo.jpg',
    'url': 'https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=600&q=80&fm=jpg',
    'label': 'Fudo Bistro & Taproom',
}


# ---------------------------------------------------------------------------
# Utilidades de imagen
# ---------------------------------------------------------------------------

def _fuente(size):
    """Devuelve una fuente TrueType si existe; si no, la default de Pillow."""
    candidatas = [
        r'C:\Windows\Fonts\arialbd.ttf',
        r'C:\Windows\Fonts\arial.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
    ]
    for ruta in candidatas:
        if os.path.exists(ruta):
            try:
                return ImageFont.truetype(ruta, size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def _placeholder(label, color, size=(900, 650)):
    """JPEG de color sólido con el nombre del plato, generado con Pillow."""
    img = Image.new('RGB', size, color)
    draw = ImageDraw.Draw(img)

    # Banda inferior más oscura para dar profundidad.
    draw.rectangle([(0, size[1] - 120), size], fill=tuple(max(c - 25, 0) for c in color))

    fuente = _fuente(52)
    lineas = textwrap.wrap(label, width=22)
    texto = '\n'.join(lineas)
    draw.multiline_text(
        (size[0] / 2, size[1] / 2 - 30),
        texto,
        font=fuente,
        fill=(255, 255, 255),
        anchor='mm',
        align='center',
        spacing=14,
    )

    fuente_pie = _fuente(24)
    draw.text(
        (size[0] / 2, size[1] - 60),
        'Imagen de ejemplo',
        font=fuente_pie,
        fill=(235, 235, 235),
        anchor='mm',
    )

    buffer = BytesIO()
    img.save(buffer, format='JPEG', quality=88)
    return buffer.getvalue()


def _descargar(url, timeout=10):
    """Devuelve bytes de imagen válidos o None si algo falla."""
    if not url:
        return None

    peticion = Request(
        url,
        headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) FudoSeed/1.0',
            'Accept': 'image/jpeg,image/png,*/*;q=0.8',
        },
    )
    try:
        with urlopen(peticion, timeout=timeout) as respuesta:
            if getattr(respuesta, 'status', 200) != 200:
                return None
            data = respuesta.read(8 * 1024 * 1024)
    except (URLError, OSError, ValueError):
        return None

    if len(data) < 1024:
        return None

    # Verifica que de verdad sea una imagen antes de guardarla.
    try:
        Image.open(BytesIO(data)).verify()
    except Exception:
        return None
    return data


def _asegurar_imagen(instancia, campo, archivo, url, etiqueta, color, contadores):
    """
    Si el archivo ya existe en el storage, no hace nada.
    Si no, descarga de Unsplash o genera placeholder, y lo guarda.
    """
    actual = getattr(instancia, campo)

    if actual and actual.name and actual.storage.exists(actual.name):
        contadores['existentes'] += 1
        return

    data = _descargar(url)
    if data is not None:
        contadores['descargadas'] += 1
        origen = 'descargada'
    else:
        data = _placeholder(etiqueta, color)
        contadores['placeholders'] += 1
        origen = 'placeholder'

    getattr(instancia, campo).save(archivo, ContentFile(data), save=False)
    instancia.save(update_fields=[campo])
    contadores['detalle'].append(f'{archivo} ({origen})')


# ---------------------------------------------------------------------------
# Comando
# ---------------------------------------------------------------------------

class Command(BaseCommand):
    help = 'Puebla la BD con 1 restaurante, 3 categorias y 8 platos (idempotente).'

    def handle(self, *args, **options):
        contadores = {
            'descargadas': 0,
            'placeholders': 0,
            'existentes': 0,
            'detalle': [],
        }

        # --- Categorías ---
        cats_creadas = 0
        for data in CATEGORIAS:
            _, creada = CategoriaMenu.objects.update_or_create(
                nombre=data['nombre'],
                defaults={
                    'icono': data['icono'],
                    'orden': data['orden'],
                    'activa': True,
                },
            )
            cats_creadas += int(creada)

        # --- InfoRestaurante (singleton) ---
        info = InfoRestaurante.objects.first()
        info_creada = info is None
        if info is None:
            info = InfoRestaurante()
        for campo, valor in INFO_RESTAURANTE.items():
            setattr(info, campo, valor)
        info.save()

        _asegurar_imagen(
            info,
            'logo',
            LOGO['archivo'],
            LOGO['url'],
            LOGO['label'],
            COLOR_LOGO,
            contadores,
        )

        # --- Platos ---
        platos_creados = 0
        for data in PLATOS:
            categoria = CategoriaMenu.objects.get(nombre=data['categoria'])
            plato, creado = Plato.objects.update_or_create(
                codigo=data['codigo'],
                defaults={
                    'nombre': data['nombre'],
                    'descripcion': data['descripcion'],
                    'precio': data['precio'],
                    'categoria': categoria,
                    'disponible': data['disponible'],
                    'es_vegano': data['es_vegano'],
                },
            )
            platos_creados += int(creado)

            _asegurar_imagen(
                plato,
                'imagen',
                data['archivo'],
                data['url'],
                data['nombre'],
                data['color'],
                contadores,
            )

        # --- Resumen ---
        total_cats = CategoriaMenu.objects.count()
        total_platos = Plato.objects.count()
        total_info = InfoRestaurante.objects.count()

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('Seed Fudo REST completado'))
        self.stdout.write(
            f'  Categorias: {total_cats} en total '
            f'({cats_creadas} creadas, {total_cats - cats_creadas} actualizadas)'
        )
        self.stdout.write(
            f'  Platos: {total_platos} en total '
            f'({platos_creados} creados, {total_platos - platos_creados} actualizados)'
        )
        self.stdout.write(
            f'  InfoRestaurante: {total_info} fila(s) '
            f'({"creada" if info_creada else "actualizada"})'
        )
        self.stdout.write(
            '  Imagenes: '
            f'{contadores["descargadas"]} descargadas, '
            f'{contadores["placeholders"]} placeholders, '
            f'{contadores["existentes"]} ya existentes'
        )
        for detalle in contadores['detalle']:
            self.stdout.write(f'    - {detalle}')
        self.stdout.write('')
