"""
Verificación de Fase 2 + 3 (modelos y serializers) — Hito 4 TI3041.

Crea datos de prueba, los serializa, fuerza los errores de validación y limpia
todo al final. No levanta servidor ni toca el front.

Uso (desde la raíz del proyecto, con el .venv activo):
    python scripts/verificar_fase2.py
"""

import json
import os
import sys
from decimal import Decimal
from io import BytesIO
from pathlib import Path

# Permite ejecutar el script desde cualquier carpeta.
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fudo_backend.settings')

import django  # noqa: E402

django.setup()

from PIL import Image  # noqa: E402
from django.core.files.uploadedfile import SimpleUploadedFile  # noqa: E402
from rest_framework.test import APIRequestFactory  # noqa: E402

from catalogo.models import CategoriaMenu, InfoRestaurante, Plato  # noqa: E402
from catalogo.serializers import (  # noqa: E402
    CategoriaMenuSerializer,
    InfoRestauranteSerializer,
    PlatoSerializer,
)

# Consola de Windows: evita UnicodeEncodeError al imprimir emojis/ñ.
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


def titulo(texto):
    print()
    print('=' * 72)
    print(texto)
    print('=' * 72)


def png_upload(nombre='verificacion.png'):
    """Genera un PNG real en memoria para el ImageField."""
    buffer = BytesIO()
    Image.new('RGB', (32, 32), (190, 30, 45)).save(buffer, format='PNG')
    return SimpleUploadedFile(nombre, buffer.getvalue(), content_type='image/png')


# Request falsa solo para que DRF construya URLs absolutas.
request = APIRequestFactory().get('/', HTTP_HOST='127.0.0.1:8000')

categoria = None
info = None
platos = []

try:
    titulo('1) Creación de datos de prueba')
    categoria = CategoriaMenu.objects.create(
        nombre='Verificación Fase 2',
        icono='🧪',
        orden=99,
        activa=True,
    )
    print(f'CategoriaMenu -> pk={categoria.pk} nombre={categoria.nombre!r} icono={categoria.icono!r}')

    info = InfoRestaurante.objects.create(
        nombre_fantasia='Fudo Verificación',
        direccion='Av. Prueba 123, Santiago',
        telefono_reservas='+56 9 0000 0000',
        horario_atencion='Lun - Sáb: 12:30 a 23:30 hrs',
        abierto_ahora=True,
    )
    print(f'InfoRestaurante -> pk={info.pk} nombre_fantasia={info.nombre_fantasia!r} abierto_ahora={info.abierto_ahora}')

    plato = Plato.objects.create(
        codigo='VERIF-001',
        nombre='Doble Bacon Smash Burger',
        descripcion='Plato de verificación con imagen PNG generada en memoria.',
        precio=Decimal('8990.00'),
        imagen=png_upload(),
        disponible=True,
        es_vegano=False,
        categoria=categoria,
    )
    platos.append(plato)
    print(f'Plato -> pk={plato.pk} codigo={plato.codigo!r} precio={plato.precio} imagen={plato.imagen.name!r}')

    titulo('2) Plato serializado (con request en contexto)')
    data = PlatoSerializer(plato, context={'request': request}).data
    print(json.dumps(data, indent=2, ensure_ascii=False))
    assert data['categoria_nombre'] == categoria.nombre, 'Falta categoria_nombre'
    assert data['imagen'].startswith('http://127.0.0.1:8000/media/platos/'), data['imagen']
    print('\nOK: categoria_nombre =', repr(data['categoria_nombre']))
    print('OK: imagen es URL absoluta ->', data['imagen'])

    titulo('3) Categoría serializada')
    print(json.dumps(CategoriaMenuSerializer(categoria).data, indent=2, ensure_ascii=False))

    titulo('4) InfoRestaurante serializado')
    print(json.dumps(
        InfoRestauranteSerializer(info, context={'request': request}).data,
        indent=2,
        ensure_ascii=False,
    ))

    titulo("5) validate_codigo: intento con codigo='X-TST' (debe fallar)")
    s = PlatoSerializer(data={
        'codigo': 'X-TST',
        'nombre': 'Plato reservado',
        'descripcion': 'Prueba de regla -TST',
        'precio': '1000.00',
        'categoria': categoria.pk,
    })
    print('is_valid():', s.is_valid())
    print(json.dumps(s.errors, indent=2, ensure_ascii=False, default=str))
    assert 'Codigo reservado para pruebas internas' in str(s.errors['codigo'][0])
    print('\nOK: mensaje exacto "Codigo reservado para pruebas internas".')

    titulo('6) validate_precio: intento con precio=0 (debe fallar)')
    s = PlatoSerializer(data={
        'codigo': 'VERIF-PRECIO-0',
        'nombre': 'Plato precio cero',
        'descripcion': 'Prueba de precio',
        'precio': '0.00',
        'categoria': categoria.pk,
    })
    print('is_valid():', s.is_valid())
    print(json.dumps(s.errors, indent=2, ensure_ascii=False, default=str))
    assert 'El precio debe ser mayor que cero.' in str(s.errors['precio'][0])
    print('\nOK: rechazado con mensaje de precio.')

    titulo('7) Plato SIN imagen (debe ser válido y guardarse)')
    s = PlatoSerializer(data={
        'codigo': 'VERIF-SIN-IMAGEN',
        'nombre': 'Plato sin fotografía',
        'descripcion': 'La imagen es opcional según el contrato.',
        'precio': '4500.00',
        'categoria': categoria.pk,
        'disponible': True,
        'es_vegano': True,
    })
    print('is_valid():', s.is_valid())
    print(json.dumps(s.errors, indent=2, ensure_ascii=False, default=str))
    assert s.is_valid(), s.errors
    plato_sin_imagen = s.save()
    platos.append(plato_sin_imagen)
    print(f'OK: creado pk={plato_sin_imagen.pk} codigo={plato_sin_imagen.codigo!r} imagen={plato_sin_imagen.imagen.name!r}')
    print('JSON resultante:')
    print(json.dumps(
        PlatoSerializer(plato_sin_imagen, context={'request': request}).data,
        indent=2,
        ensure_ascii=False,
    ))

    titulo('8) PATCH parcial: {"disponible": false} (contrato, decisión 4)')
    s = PlatoSerializer(instance=plato, data={'disponible': False}, partial=True)
    print('is_valid():', s.is_valid())
    assert s.is_valid(), s.errors
    plato_actualizado = s.save()
    print(json.dumps(
        PlatoSerializer(plato_actualizado, context={'request': request}).data,
        indent=2,
        ensure_ascii=False,
    ))
    assert plato_actualizado.disponible is False
    # El resto de campos no enviados debe conservarse intacto.
    assert plato_actualizado.nombre == 'Doble Bacon Smash Burger'
    assert plato_actualizado.imagen.name == 'platos/verificacion.png'
    print('OK: disponible=False y los demás campos intactos.')

    titulo('9) Admin singleton: has_add_permission bloquea la segunda fila')
    from django.contrib.admin.sites import AdminSite

    from catalogo.admin import InfoRestauranteAdmin

    class FakeUser:
        def has_perm(self, *args, **kwargs):
            return True

    class FakeRequest:
        user = FakeUser()

    info_admin = InfoRestauranteAdmin(InfoRestaurante, AdminSite())
    con_fila = info_admin.has_add_permission(FakeRequest())
    print('Con 1 fila existente -> has_add_permission =', con_fila)
    assert con_fila is False

    info.delete()
    sin_fila = info_admin.has_add_permission(FakeRequest())
    print('Con 0 filas (tras borrar) -> has_add_permission =', sin_fila)
    assert sin_fila is True

    # Se recrea para que la limpieza final también lo borre.
    info = InfoRestaurante.objects.create(
        nombre_fantasia='Fudo Verificación',
        direccion='Av. Prueba 123, Santiago',
        telefono_reservas='+56 9 0000 0000',
        horario_atencion='Lun - Sáb: 12:30 a 23:30 hrs',
        abierto_ahora=True,
    )
    print('OK: singleton operativo (1 fila -> bloqueado, 0 filas -> permitido).')

finally:
    titulo('10) Limpieza de datos de prueba')
    for p in platos:
        if p.imagen:
            p.imagen.delete(save=False)  # borra el archivo de media/
        p.delete()
    if info is not None:
        info.delete()
    if categoria is not None:
        categoria.delete()

    print('Platos de verificación restantes:', Plato.objects.filter(codigo__startswith='VERIF-').count())
    print('Categorías de verificación restantes:', CategoriaMenu.objects.filter(nombre='Verificación Fase 2').count())
    print('InfoRestaurante restantes:', InfoRestaurante.objects.filter(nombre_fantasia='Fudo Verificación').count())
    print('Totales en BD -> categorias:', CategoriaMenu.objects.count(),
          '| platos:', Plato.objects.count(),
          '| info:', InfoRestaurante.objects.count())
