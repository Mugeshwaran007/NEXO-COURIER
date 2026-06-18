from django.contrib import admin
from django.urls import path, include
from .views import home
from django.urls import include, path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
urlpatterns = [
    path('admin/', admin.site.urls),

    path(
        'api/',
        include('tracking.urls')
    ),
    path(
        'api/token/',
        TokenObtainPairView.as_view(),
    ),

    path(
        'api/token/refresh/',
        TokenRefreshView.as_view(),
    ),
    path(
        'dashboard/',
        include('analytics_app.urls')
    ),
    path(
        'analytics/',
        include('analytics_app.urls')
    ),
    path('', home),
    path(
        '',
        include('accounts.urls')
    ),
    path(
        '',
        include('delivery.urls')
    ),
    path(
        '',
        include('hubs.urls')
    ),
    path(
        '',
        include('shipments.urls')
    ),
    path(
        '',
        include('shipments.urls')
    ),
    path(
        "accounts/",
        include("allauth.urls")
    ),
]
from django.conf import settings
from django.conf.urls.static import static
if settings.DEBUG:

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )