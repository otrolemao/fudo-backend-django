"""
Rutas de la app catalogo. Se incluyen bajo el prefijo /api/ en fudo_backend/urls.py.

Rutas finales expuestas:
    GET    /api/restaurante/          InfoRestauranteView (objeto único)
    GET    /api/categorias/           CategoriaMenuViewSet.list (array plano)
    GET    /api/platos/               PlatoViewSet.list (array plano)
    POST   /api/platos/               PlatoViewSet.create (Bearer)
    GET    /api/platos/<pk>/          PlatoViewSet.retrieve
    PATCH  /api/platos/<pk>/          PlatoViewSet.partial_update (Bearer)
    DELETE /api/platos/<pk>/          PlatoViewSet.destroy (Bearer)
"""

from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import CategoriaMenuViewSet, InfoRestauranteView, PlatoViewSet

# DefaultRouter genera /platos/ y /platos/<pk>/ con slash final, que es
# exactamente lo que el front construye (`/api/platos/${dish.id}/`).
router = DefaultRouter()
router.register(r'platos', PlatoViewSet, basename='plato')

urlpatterns = [
    path('restaurante/', InfoRestauranteView.as_view(), name='restaurante'),
    # Solo se expone el listado; el front no consume /api/categorias/<pk>/.
    path(
        'categorias/',
        CategoriaMenuViewSet.as_view({'get': 'list'}),
        name='categoria-list',
    ),
] + router.urls
