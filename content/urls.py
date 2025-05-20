from django.urls import path

from . import views

urlpatterns = [
    path('add_content_data/', views.add_content_data, name='add_content_data'),
    path('content_data_list/<uuid:menu_id>/', views.content_data_list_filter_by_menu, name='content_data_list'),
]

