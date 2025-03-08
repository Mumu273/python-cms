from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProjectAPIView

router = DefaultRouter()

router.register('project', ProjectAPIView, basename='project')

urlpatterns = [
     path(r'', include(router.urls)),
 ]
