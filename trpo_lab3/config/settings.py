import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "lab4-dev-key-change-me-not-for-production-0123456789abcdef",
)
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "rest_framework",
    "drf_spectacular",
    "api",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "api.middleware.rate_limit.RateLimitMiddleware",
    "django.middleware.common.CommonMiddleware",
    "api.middleware.forbidden.ForbiddenMiddleware",
]

ROOT_URLCONF = "config.urls"
APPEND_SLASH = False
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "OPTIONS": {"context_processors": []},
    },
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("POSTGRES_DB", "numsys"),
        "USER": os.environ.get("POSTGRES_USER", "postgres"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
        "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
    }
}

LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Minsk"
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_AUTHENTICATION_CLASSES": ["api.authentication.UserIdAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["api.permissions.AccountRequired"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "UNAUTHENTICATED_USER": None,
    "EXCEPTION_HANDLER": "api.errors.api_exception_handler",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Перевод чисел между системами счисления",
    "DESCRIPTION": (
        "HTTP API лабораторной №4. Переводит целое число из системы с основанием P "
        "в систему с основанием Q (от 2 до 16).\n\n"
        "Вход: POST /api/auth/login. Дальше заголовок X-User-Id — идентификатор из ответа.\n\n"
        "Лимит: 5 запросов за 60 секунд с одного IP. При превышении ответ 429 "
        "и заголовок Retry-After. Страницы документации /api/docs и /api/schema в лимит не входят.\n\n"
        "Пути /api/admin доступны только роли admin. Иначе middleware отвечает 403."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
    "SERVERS": [
        {"url": "http://127.0.0.1:8000", "description": "Локальный сервер"},
    ],
    "TAGS": [
        {"name": "auth", "description": "Вход"},
        {"name": "convert", "description": "Перевод числа и история"},
        {"name": "admin", "description": "Действия администратора"},
    ],
    # Интерфейс Swagger UI берётся с CDN официального пакета swagger-ui.
    "SWAGGER_UI_DIST": "https://unpkg.com/swagger-ui-dist@5",
    "SWAGGER_UI_FAVICON_HREF": "https://unpkg.com/swagger-ui-dist@5/favicon-32x32.png",
    "SWAGGER_UI_SETTINGS": {
        "deepLinking": True,
        "persistAuthorization": True,
        "displayRequestDuration": True,
    },
    "POSTPROCESSING_HOOKS": [
        "drf_spectacular.hooks.postprocess_schema_enums",
        "api.schema.add_retry_after_header",
    ],
}
