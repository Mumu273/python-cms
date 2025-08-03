from django.urls import path
from . import views

urlpatterns = [
    path('deleted/<str:model_name>/<uuid:obj_id>', views.recover_deleted, name='recover_deleted'),
]