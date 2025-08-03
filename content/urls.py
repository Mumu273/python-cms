# content/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # path('add_content_page/<uuid:menu_id>/', views.add_content_page, name='add_content_page'),
    path('add_content_data/<uuid:menu_id>/', views.add_content_data, name='add_content_data'),
    path('content_data_list/<uuid:menu_id>/', views.content_data_list, name='content_data_list'),
    path('get_component_form/<uuid:component_id>/', views.get_component_form, name='get_component_form'),
    path('get_component_form_update/<uuid:component_id>/<uuid:content_id>/', views.get_component_form_update, name='get_component_form_update'),
    path('view_component_form/<uuid:component_id>/<uuid:content_id>/', views.view_component_form, name='view_component_form'),
    path('update_content_data/<uuid:content_id>/', views.update_content_data, name='update_content_data'),
    path('delete_content_data/<uuid:content_id>/', views.delete_content, name='delete_content_data'),
    path('view_content_data/<uuid:content_id>/', views.view_content, name='view_content_data'),
]