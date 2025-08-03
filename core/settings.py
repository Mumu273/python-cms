import os
from django.utils.translation import gettext_lazy as _
from datetime import timedelta
from pathlib import Path
from decouple import config, Csv

# Define the base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent

# Security configuration
SECRET_KEY = config("SECRET_KEY", default="replace_me_with_a_secure_key")

# Use a boolean for `IN_PRODUCTION` for easier checks
IN_PRODUCTION = config("IN_PRODUCTION", default=True, cast=bool)

# CSRF trusted origins and CORS configuration
CSRF_TRUSTED_ORIGINS = ["http://localhost:*"]
CORS_ALLOW_CREDENTIALS = True

# Custom Middleware configuration
CUSTOM_MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    # "external.middleware.error_message.GlobalExceptionMiddleware"
]

# Enable debug-related middleware in non-production environments
if not IN_PRODUCTION:
    DEBUG = True
    ALLOWED_HOSTS = ["*"]
    CORS_ALLOWED_ORIGINS = ["http://localhost:*"]
    CUSTOM_MIDDLEWARE.extend(
        [
            "external.middleware.ip_address.PrintIpAddressMiddleware",
            "external.middleware.raw_query.SQLLoggingMiddleware",
            # "external.middleware.request_logging.RequestLoggingMiddleware",
        ]
    )
else:
    DEBUG = False
    ALLOWED_HOSTS = [""]
    CORS_ALLOW_ALL_ORIGINS = True


# Custom and third-party app configurations
CUSTOM_APPS = [
    "project",
    "menu",
    "component",
    "authentication",
    "content",
    "user",
    "language",
    "widget_tweaks"
]  # Add your custom apps here

INSTALLED_LIBRARIES = [
    "rest_framework",
    "corsheaders",
    "drf_spectacular",
    # "rest_framework_simplejwt.token_blacklist",
    "django_ckeditor_5",
]


INSTALLED_APPS = (
    [
        # "jazzmin",  # For admin UI customization
        "django.contrib.admin",
        "django.contrib.auth",
        "django.contrib.contenttypes",
        "django.contrib.sessions",
        "django.contrib.messages",
        "django.contrib.staticfiles",
    ]
    + CUSTOM_APPS
    + INSTALLED_LIBRARIES
)


MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
] + CUSTOM_MIDDLEWARE


# Template configuration
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# URL and WSGI configurations
ROOT_URLCONF = "core.urls"
WSGI_APPLICATION = "core.wsgi.application"

# Database configuration
DATABASES = {
    "default": {
        "ENGINE": config("DB_ENGINE", cast=str),
        "NAME": config("DB_NAME", cast=str),
        "USER": config("DB_USER", cast=str),
        "PASSWORD": config("DB_PASSWORD", cast=str),
        "HOST": config("DB_HOST", cast=str),
        "PORT": config("DB_PORT", cast=int),
    }
}

# Authentication and password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Django Rest Framework configuration
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework.authentication.BasicAuthentication",
        # "rest_framework_simplejwt.authentication.JWTAuthentication",
        # "authentication.auth_backend.ProjectJWTAuthentication",
    ),
}

# Language and timezone settings
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Dhaka"
USE_I18N = True
USE_TZ = True

# Static and media file settings
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static/collect_static"
STATICFILES_DIRS = [BASE_DIR / "static"]

#File size settings
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024



MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Auto field type
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Custom User model
# AUTH_USER_MODEL = ""
AUTH_USER_MODEL = 'user.UserModel'
LOGIN_URL = '/login/'
AUTHENTICATION_BACKENDS = [
    'authentication.email_backend.EmailBackend',
    'django.contrib.auth.backends.ModelBackend',
    # 'authentication.auth_backend.ProjectJWTAuthentication',
]


# File upload settings
DATA_UPLOAD_MAX_MEMORY_SIZE = 1 * 1024 * 1024 * 1024  # 1 GB
FILE_UPLOAD_MAX_MEMORY_SIZE = 1 * 1024 * 1024 * 1024  # 1 GB

SESSION_COOKIE_AGE = 30000


# JWT configuration
# SIMPLE_JWT = {
#     "ACCESS_TOKEN_LIFETIME": timedelta(minutes=5),
#     "REFRESH_TOKEN_LIFETIME": timedelta(days=60),
#     "ROTATE_REFRESH_TOKENS": True,
#     "BLACKLIST_AFTER_ROTATION": True,
#     "UPDATE_LAST_LOGIN": True,
#     "ALGORITHM": "HS256",
#     "SIGNING_KEY": SECRET_KEY,
#     "AUTH_HEADER_TYPES": ("Bearer",),
#     "AUTH_HEADER_NAME": "HTTP_AUTHORIZATION",
#     "USER_ID_FIELD": "id",
#     "USER_ID_CLAIM": "user_id",
#     "SERVE_INCLUDE_SCHEMA": True,
#     "SERVE_PUBLIC": True,
#     "USE_SESSION_AUTH": False,
# }

try:
    SIMPLE_JWT = {
        "ACCESS_TOKEN_LIFETIME": timedelta(minutes=int(config("ACCESS_TOKEN_LIFETIME_MINUTES", default=5))),
        "REFRESH_TOKEN_LIFETIME": timedelta(days=int(config("REFRESH_TOKEN_LIFETIME_DAYS", default=60))),
        "ROTATE_REFRESH_TOKENS": config("ROTATE_REFRESH_TOKENS", cast=bool, default=True),
        "BLACKLIST_AFTER_ROTATION": config("BLACKLIST_AFTER_ROTATION", cast=bool, default=True),
        "UPDATE_LAST_LOGIN": config("UPDATE_LAST_LOGIN", cast=bool, default=True),
        "ALGORITHM": config("JWT_ALGORITHM", default="HS256"),
        "SIGNING_KEY": config("JWT_SIGNING_KEY", default=SECRET_KEY),
        "AUTH_HEADER_TYPES": tuple(config("AUTH_HEADER_TYPES", cast=Csv(), default="Bearer")),
        "AUTH_HEADER_NAME": config("AUTH_HEADER_NAME", default="HTTP_AUTHORIZATION"),
        "USER_ID_FIELD": config("USER_ID_FIELD", default="id"),
        "USER_ID_CLAIM": config("USER_ID_CLAIM", default="user_id"),
        "SERVE_INCLUDE_SCHEMA": config("SERVE_INCLUDE_SCHEMA", cast=bool, default=True),
        "SERVE_PUBLIC": config("SERVE_PUBLIC", cast=bool, default=True),
        "USE_SESSION_AUTH": config("USE_SESSION_AUTH", cast=bool, default=False),
    }
except Exception as e:
    print("SIMPLE_JWT config error:", e)


# CKEditor configuration
CKEDITOR_BASEPATH = "/static/ckeditor/ckeditor/"
CKEDITOR_CONFIGS = {
    "default": {
        "toolbar": "full",
        "height": 300,
        "width": "100%",
    },
}

# Spectacular settings for API schema generation
SPECTACULAR_SETTINGS = {
    "TITLE": "CMS",
    "DESCRIPTION": "A fine product built with Django",
    "VERSION": "1.0.0",
    "SWAGGER_UI_SETTINGS": {
        "deepLinking": True,
        "persistAuthorization": True,
        "docExpansion": "none",
    },
    "DEFAULT_AUTO_SCHEMA": "drf_spectacular.openapi.AutoSchema",
    'AUTHENTICATION_WHITELIST': [
        'authentication.auth_backend.ProjectJWTAuthentication',
    ],
    "SECURITY": [{"BearerAuth": []}],
    "COMPONENTS": {
        "securitySchemes": {  # 👈 This defines the lock type
            "BearerAuth": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT"
            }
        }
    },
    "SERVE_INCLUDE_SCHEMA": False,
    "SERVE_PUBLIC": True,
    "USE_SESSION_AUTH": False,
    "REDUCER": "drf_spectacular.reducing.RouterDepthReducer",
    "COMPONENT_SPLIT_REQUEST": True,
    "SWAGGER_UI_DIST": "https://cdn.jsdelivr.net/npm/swagger-ui-dist@latest",
    "SWAGGER_UI_FAVICON_HREF": STATIC_URL + "images/api.ico",
}


