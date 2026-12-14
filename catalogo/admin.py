"""
Django Admin del catálogo Fudo REST.

Objetivo: poder poblar la carta y cargar imágenes desde /admin/ sin tocar la
consola de Django (lo exige el checklist de validación en vivo del Hito 4).
"""

from django.contrib import admin

from .models import CategoriaMenu, InfoRestaurante, Plato


@admin.register(CategoriaMenu)
class CategoriaMenuAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'icono', 'orden', 'activa')
    list_editable = ('orden', 'activa')
    list_filter = ('activa',)
    search_fields = ('nombre',)
    ordering = ('orden', 'nombre')


@admin.register(Plato)
class PlatoAdmin(admin.ModelAdmin):
    list_display = (
        'codigo',
        'nombre',
        'categoria',
        'precio',
        'disponible',
        'es_vegano',
    )
    # Permite apagar/encender disponibilidad desde el listado sin entrar al detalle.
    list_editable = ('disponible',)
    list_filter = ('disponible', 'es_vegano', 'categoria')
    search_fields = ('codigo', 'nombre', 'descripcion')
    list_select_related = ('categoria',)
    ordering = ('id',)


@admin.register(InfoRestaurante)
class InfoRestauranteAdmin(admin.ModelAdmin):
    """
    Singleton conceptual.

    - `has_add_permission` bloquea el botón "Agregar" cuando ya existe una fila,
      de modo que nunca haya dos configuraciones compitiendo por /api/restaurante/.
    - La fila existente se edita normalmente (botón "Modificar").
    - Se permite borrar: si se elimina, el botón "Agregar" reaparece y se puede
      volver a crear. Ese es el mecanismo de reinicio.
    """

    list_display = (
        'nombre_fantasia',
        'direccion',
        'telefono_reservas',
        'horario_atencion',
        'abierto_ahora',
    )
    list_editable = ('abierto_ahora',)
    search_fields = ('nombre_fantasia', 'direccion')
    fieldsets = (
        ('Identidad del local', {
            'fields': ('nombre_fantasia', 'direccion', 'telefono_reservas'),
        }),
        ('Operación', {
            'fields': ('horario_atencion', 'abierto_ahora'),
        }),
        ('Multimedia', {
            'fields': ('logo',),
        }),
    )

    def has_add_permission(self, request):
        # Solo se permite crear la fila si todavía no existe ninguna.
        if InfoRestaurante.objects.exists():
            return False
        return super().has_add_permission(request)
