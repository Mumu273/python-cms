from django.urls import path, include
from rest_framework.routers import DefaultRouter
# from .views import ProjectAPIView
from . import views

urlpatterns = [
    path('project_list/', views.project_list_view, name='project_list'),
]


# router = DefaultRouter()
#
# router.register('project', ProjectAPIView, basename='project')
#
# urlpatterns = [
#      path(r'', include(router.urls)),
#  ]
