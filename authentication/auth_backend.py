from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.exceptions import AuthenticationFailed, InvalidToken
from rest_framework_simplejwt.tokens import UntypedToken
from django.contrib.auth.models import AnonymousUser

class ProjectJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        # 🔒 Step 1: Check if token is blacklisted
        jti = validated_token.get("jti", None)
        if jti and BlacklistedToken.objects.filter(token__jti=jti).exists():
            raise AuthenticationFailed("Token has been blacklisted.")

        # ✅ Step 2: Extract project info from token
        project_id = validated_token.get("project_id", None)
        if not project_id:
            raise AuthenticationFailed("No project ID in token.")

        user = AnonymousUser()
        user.project_id = validated_token.get("project_id")
        return user
