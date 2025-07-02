# users/serializers.py

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import update_last_login
from rest_framework_simplejwt.settings import api_settings
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from user.models import UserModel
from project.models import Project

class CustomTokenObtainPairSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()
    api_key = serializers.CharField()
    secret_key = serializers.CharField()

    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")
        api_key = attrs.get("api_key")
        secret_key = attrs.get("secret_key")

        # ✅ 1. Check user
        user = authenticate(email=email, password=password)
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
        if not user.is_active:
            raise serializers.ValidationError("User is inactive.")

        # ✅ 2. Check project
        try:
            project = Project.objects.get(api_key=api_key, secret_key=secret_key)
        except Project.DoesNotExist:
            raise serializers.ValidationError("Invalid API key or secret key.")

        # ✅ 3. Generate token FOR the user
        refresh = RefreshToken.for_user(user)
        refresh['project_id'] = str(project.id)
        refresh['api_key'] = project.api_key

        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user_id': user.id,
            'project_id': project.id
        }

class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()




