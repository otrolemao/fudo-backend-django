"""
Serializers del catálogo Fudo REST (Hito 4 - TI3041).

Contrato que consume el front Vite (src/main.js):
    CategoriaMenu -> id, nombre, icono, orden, activa
    Plato         -> id, codigo, nombre, descripcion, precio, imagen,
                     disponible, es_vegano, categoria (int), categoria_nombre
    InfoRestaurante -> nombre_fantasia, direccion, telefono_reservas,
                       horario_atencion, logo, abierto_ahora

Nota sobre URLs de imágenes: DRF construye la URL absoluta
(http://127.0.0.1:8000/media/...) cuando el serializer recibe `request` en el
contexto. Si no hay request (scripts, shell), devuelve la ruta relativa
/media/..., que el front también resuelve (resolveMediaUrl en main.js).
"""

from rest_framework import serializers

from .models import CategoriaMenu, InfoRestaurante, Plato


class CategoriaMenuSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaMenu
        fields = ['id', 'nombre', 'icono', 'orden', 'activa']


class PlatoSerializer(serializers.ModelSerializer):
    # Indicador 8: nombre legible de la categoria padre, sin escritura.
    categoria_nombre = serializers.ReadOnlyField(source='categoria.nombre')

    # Indicador 9: la imagen es opcional y se despacha como URL.
    # use_url=True (default) + request en contexto => URL absoluta.
    imagen = serializers.ImageField(
        required=False,
        allow_null=True,
        use_url=True,
    )

    class Meta:
        model = Plato
        fields = [
            'id',
            'codigo',
            'nombre',
            'descripcion',
            'precio',
            'imagen',
            'disponible',
            'es_vegano',
            'categoria',
            'categoria_nombre',
        ]
        read_only_fields = ['id', 'categoria_nombre']

    def validate_codigo(self, value):
        codigo = (value or '').strip()
        if not codigo:
            raise serializers.ValidationError('El código es obligatorio.')
        # Regla de integración con el sistema central de Fudo:
        # ningún código puede terminar en -TST (case-insensitive).
        if codigo.upper().endswith('-TST'):
            raise serializers.ValidationError('Codigo reservado para pruebas internas')
        return codigo

    def validate_precio(self, value):
        # DecimalField ya garantiza un decimal válido; aqui se aplica la regla de negocio.
        if value is None or value <= 0:
            raise serializers.ValidationError('El precio debe ser mayor que cero.')
        return value


class InfoRestauranteSerializer(serializers.ModelSerializer):
    # Logo opcional y como URL absoluta cuando hay request en contexto.
    logo = serializers.ImageField(
        required=False,
        allow_null=True,
        use_url=True,
    )

    class Meta:
        model = InfoRestaurante
        # Se omite 'id' a proposito: el contrato del front espera un objeto unico
        # sin identificador; el modelo sigue teniendo su pk internamente.
        fields = [
            'nombre_fantasia',
            'direccion',
            'telefono_reservas',
            'horario_atencion',
            'logo',
            'abierto_ahora',
        ]
