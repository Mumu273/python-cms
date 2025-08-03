from django.urls import path
from . import views


urlpatterns = [
    # Login as home page
    path('', views.login_view, name='home'),
    
    # Authentication URLs
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),  # CHANGED THIS LINE - pointing to logout_view
    
    # User dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
  
]