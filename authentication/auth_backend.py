from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.contrib.auth.models import AnonymousUser

class ProjectJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        project_id = validated_token.get("project_id", None)
        if not project_id:
            raise AuthenticationFailed("No project ID in token")

        user = AnonymousUser()
        user.project_id = project_id
        user.domain = validated_token.get("domain")
        user.project_code = validated_token.get("project_code")

        return user
