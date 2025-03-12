from django.urls import path, include
from . import views

urlpatterns = [
    path('menu_list/', views.menu_list_view, name='menu_list'),
    # path('add_menu/', views.add_project, name='add_project'),
]