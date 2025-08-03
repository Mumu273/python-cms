from django.urls import path
from authentication.jwt_auth_views import CustomTokenObtainPairView
from rest_framework_simplejwt.views import TokenRefreshView
from authentication.jwt_auth_views import CustomTokenRefreshView, LogoutView

urlpatterns = [
    path("api/token/", CustomTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", CustomTokenRefreshView.as_view(), name="token_refresh"),
    path("logout/", LogoutView.as_view(), name="logout_from_web"),
]