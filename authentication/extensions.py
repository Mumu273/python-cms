from drf_spectacular.extensions import OpenApiAuthenticationExtension

class ProjectJWTAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = 'authentication.auth_backend.ProjectJWTAuthentication'  # full import path
    name = 'BearerAuth'  # this must match the name in SPECTACULAR_SETTINGS["SECURITY"]

    def get_security_definition(self, auto_schema):
        return {
            'type': 'http',
            'scheme': 'bearer',
            'bearerFormat': 'JWT'
        }