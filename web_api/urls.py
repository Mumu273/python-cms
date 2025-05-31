from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProjectAPIView

router = DefaultRouter()

# router.register('project/<str:project_code>', ProjectAPIView, basename='project')

urlpatterns = [
     path(r'', include(router.urls)),
    path('project/<str:project_code>/', ProjectAPIView.as_view({'get': 'list'}), name='project-by-code'),
 ]
