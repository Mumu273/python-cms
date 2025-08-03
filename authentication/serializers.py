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
from rest_framework_simplejwt.tokens import Token

class ProjectRefreshToken(Token):
    token_type = "refresh"
    lifetime = api_settings.REFRESH_TOKEN_LIFETIME

class ProjectAccessToken(Token):
    token_type = "access"
    lifetime = api_settings.ACCESS_TOKEN_LIFETIME

class CustomTokenObtainPairSerializer(serializers.Serializer):
    api_key = serializers.CharField()
    secret_key = serializers.CharField()

    def validate(self, attrs):
        api_key = attrs.get("api_key")
        secret_key = attrs.get("secret_key")

        try:
            project = Project.objects.get(api_key=api_key, secret_key=secret_key)
        except Project.DoesNotExist:
            raise serializers.ValidationError("Invalid API key or secret key.")

        # Create access & refresh tokens with custom claims
        refresh = ProjectRefreshToken()
        access = ProjectAccessToken()

        for token in (refresh, access):
            token['project_id'] = str(project.id)
            token['domain'] = project.domain
            token['project_code'] = project.project_code or ""

        return {
            'access': str(access),
            'refresh': str(refresh),
        }


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()




