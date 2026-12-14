"""
Rutas de la app catalogo (Fase 4).

Aqui se registrara el router de DRF, por ejemplo:

    from rest_framework.routers import DefaultRouter
    from .views import InfoRestauranteView, CategoriaMenuViewSet, PlatoViewSet

    router = DefaultRouter()
    router.register(r'platos', PlatoViewSet, basename='plato')

    urlpatterns = [
        path('restaurante/', InfoRestauranteView.as_view(), name='restaurante'),
        path('categorias/', CategoriaMenuViewSet.as_view({'get': 'list'}), name='categorias'),
    ] + router.urls

Por ahora queda vacio a proposito: en esta fase solo existen las rutas JWT.
"""

urlpatterns = []
