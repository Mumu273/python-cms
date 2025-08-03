from django.contrib import admin
from external.swagger.swagger import (
    SpectacularSwaggerView,
    SpectacularAPIView,
    SpectacularRedocView,
)

from core import settings
from django.urls import path, include
from django.conf.urls.static import static
from django.views.generic.base import RedirectView
from django.contrib.auth import views as auth_views

# Swagger Urls
swagger_urlpatterns = [
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger_ui",
    ),
    path(
        "api/schema/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
]
# Custom Apps Urls
api_urlpatterns = []

# Django Ckeditor 5 urls
ckeditor_urlpatterns = [path("ckeditor5/", include("django_ckeditor_5.urls"))]

# accounts_urlpatterns = [
#     path('accounts/login/', RedirectView.as_view(pattern_name='login', permanent=True)),
# ]

urlpatterns = (
   [
        path("admin/", admin.site.urls),
        # Include authentication URLs
        path("", include('authentication.urls')),
        # path("jwt_auth/", include('authentication.jwt_auth_urls')),
        path("projects/", include('project.urls')),
        path("menus/<uuid:project_id>/", include('menu.urls')),
        path("components/", include('component.urls')),
        path("content/", include('content.urls')),
        path("user/", include('user.urls')),
        path("web_api/", include('web_api.urls')),
        path("sidebar/", include('sidebar.urls')),
        path("recover/", include('recover_deleted.urls')),
    ]
    + swagger_urlpatterns
    + api_urlpatterns
    + ckeditor_urlpatterns
)


urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
