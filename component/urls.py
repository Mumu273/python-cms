from django.urls import path

from . import views

urlpatterns = [
    path('component_mapping_list/', views.component_mapping_list, name='component_mapping_list'),
    path('add_component_mapping/', views.add_component_mapping, name='add_component_mapping'),
]

