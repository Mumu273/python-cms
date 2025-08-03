from django.urls import path

from . import views

urlpatterns = [
    path('menu/', views.sidebar_view, name='sidebar'),
]