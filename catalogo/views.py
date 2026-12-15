"""
Vistas del catálogo Fudo REST (Hito 4 - TI3041).

Contrato consumido por el front Vite:
    GET    /api/restaurante/   -> objeto único (AllowAny)
    GET    /api/categorias/    -> array plano de categorías activas (AllowAny)
    GET    /api/platos/        -> array plano (AllowAny)
    GET    /api/platos/<pk>/   -> objeto (AllowAny)
    POST   /api/platos/        -> 201 (Bearer)
    PATCH  /api/platos/<pk>/   -> 200 (Bearer)
    DELETE /api/platos/<pk>/   -> 204 (Bearer)

No se definen parser_classes: DRF usa por defecto JSONParser, FormParser y
MultiPartParser, que es justo lo que el front necesita (JSON o multipart).
Tampoco se activa paginación: el front exige arrays planos.
"""

from rest_framework import generics, viewsets
from rest_framework.exceptions import NotFound
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly

from .models import CategoriaMenu, InfoRestaurante, Plato
from .serializers import (
    CategoriaMenuSerializer,
    InfoRestauranteSerializer,
    PlatoSerializer,
)


class InfoRestauranteView(generics.RetrieveAPIView):
    """
    GET /api/restaurante/  -> 200 con un objeto; 404 si no hay configuración.

    Es un singleton conceptual: se devuelve la primera (y única) fila.
    Sin fila se responde 404 controlado, nunca 500: el front interpreta
    !res.ok como "sin conexión/datos" y muestra su banner, sin romperse.
    """

    serializer_class = InfoRestauranteSerializer
    permission_classes = [AllowAny]

    def get_object(self):
        info = InfoRestaurante.objects.first()
        if info is None:
            raise NotFound('No hay informacion del restaurante configurada.')
        return info


class CategoriaMenuViewSet(viewsets.ReadOnlyModelViewSet):
    """
    GET /api/categorias/ (y /api/categorias/<pk>/ si se registra en router).

    Solo lectura: el front nunca crea ni modifica categorías.
    Se filtran las inactivas en el servidor (además del filtro del cliente).
    """

    serializer_class = CategoriaMenuSerializer
    permission_classes = [AllowAny]
    queryset = CategoriaMenu.objects.filter(activa=True)


class PlatoViewSet(viewsets.ModelViewSet):
    """
    /api/platos/ y /api/platos/<pk>/ con pk numérico (lookup_field por defecto).

    - Lectura anónima permitida (IsAuthenticatedOrReadOnly).
    - POST / PATCH / DELETE exigen Authorization: Bearer <access> -> 401 sin token.
    - Sin paginación (queda un array plano).
    """

    serializer_class = PlatoSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    queryset = Plato.objects.select_related('categoria')
