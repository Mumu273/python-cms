from django.urls import path, include
from rest_framework.routers import DefaultRouter
# from .views import ProjectAPIView
from . import views

urlpatterns = [
    path('project_category_list/', views.project_category_list, name='project_category_list'),
    path('add_project_category/', views.add_project_category, name='add_project_category'),
    path('update_project_category/<uuid:category_id>/', views.update_project_category, name='update_project_category'),
    path('delete_project_category/<uuid:category_id>/', views.delete_project_category, name='delete_project_category'),


    path('project_list/', views.project_list_view, name='project_list'),
    path('add_project/', views.add_project, name='add_project'),
    path('update_project/<project_id>/', views.update_project, name='update_project'),
    path('delete_project/<uuid:project_id>/', views.delete_project, name='delete_project'),

    path('download_keys/<uuid:project_id>/', views.download_keys, name='download_keys')
]


# router = DefaultRouter()
#
# router.register('project', ProjectAPIView, basename='project')
#
# urlpatterns = [
#      path(r'', include(router.urls)),
#  ]
