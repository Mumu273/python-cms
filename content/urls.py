from django.urls import path

from . import views

urlpatterns = [
    path('add_content_data/', views.add_content_data, name='add_content_data'),
]

