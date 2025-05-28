from django.urls import path
from .jwt_auth_views import CustomTokenLoginView

urlpatterns = [
    path('web-login/', CustomTokenLoginView.as_view(), name='custom_login'),
]