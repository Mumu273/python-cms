# decorators.py
import jwt
from django.conf import settings
from django.contrib.auth.models import User
from django.http import JsonResponse


def jwt_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        token = request.COOKIES.get('access_token')
        if not token:
            return JsonResponse({'error': 'Unauthorized'}, status=401)

        try:
            # Decode the token to check if it's valid
            decoded_token = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            request.user = User.objects.get(id=decoded_token['user_id'])
        except jwt.ExpiredSignatureError:
            return JsonResponse({'error': 'Token has expired'}, status=401)
        except jwt.InvalidTokenError:
            return JsonResponse({'error': 'Invalid token'}, status=401)

        return view_func(request, *args, **kwargs)

    return _wrapped_view
