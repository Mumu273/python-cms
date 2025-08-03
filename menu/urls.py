# from django.urls import path, include
# from . import views

# urlpatterns = [
#     path('select_project/', views.select_project, name='select_project'),
#     path('menu_list/', views.menu_list_view, name='menu_list'),
#     # path('add_menu/', views.add_project, name='add_project'),
# ]

from django.urls import path
from . import views

urlpatterns = [
    # path('select_project/', views.select_project, name='select_project'),
    path('menu_list/', views.menu_list_view, name='menu_list'),
    path('add_menu/', views.add_menu_view, name='add_menu'),
    path('update_menu/<uuid:menu_id>/', views.update_menu_view, name='update_menu'),
    path('delete_menu/<uuid:menu_id>/', views.delete_menu, name='delete_menu'),
]