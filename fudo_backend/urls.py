"""
URL configuration for fudo_backend project.

Contrato oficial del Hito 4 (matriz de endpoints, guia v3 pagina 5):
    GET    /api/restaurante/        200
    GET    /api/categorias/         200
    GET    /api/platos/             200
    GET    /api/platos/<id>/        200
    POST   /api/token/              200
    POST   /api/token/refresh/      200
    POST   /api/platos/             201  (Bearer)
    PATCH  /api/platos/<id>/        200  (Bearer)
    DELETE /api/platos/<id>/        204  (Bearer)
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('admin/', admin.site.urls),

    # --- Autenticacion JWT (SimpleJWT) ---
    # POST {"username": ..., "password": ...} -> {"access": ..., "refresh": ...}
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    # POST {"refresh": ...} -> {"access": ...}
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # --- Endpoints de negocio (app catalogo) ---
    # Incluye: /api/restaurante/, /api/categorias/ y /api/platos/ (+ <pk>/).
    # Van despues de las rutas de token para que /api/token/ se resuelva primero.
    path('api/', include('catalogo.urls')),
]

# Sirve /media/ (imagenes de platos y logo) en desarrollo.
# static() devuelve [] automaticamente cuando DEBUG=False.
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
