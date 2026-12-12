import hashlib
import secrets

from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework.authentication import BaseAuthentication


def verify_password(password, stored):
    """Проверяет пароль против строки pbkdf2_sha256$итерации$соль$хеш из SQL-сида."""
    try:
        algorithm, iterations, salt, digest = stored.split("$")
        iterations = int(iterations)
    except (AttributeError, ValueError):
        return False
    if algorithm != "pbkdf2_sha256":
        return False
    check = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations
    ).hex()
    return secrets.compare_digest(check, digest)


class UserIdAuthentication(BaseAuthentication):
    """Учётную запись уже нашёл ForbiddenMiddleware и положил в request.account."""

    def authenticate(self, request):
        account = getattr(request, "account", None)
        if account is None:
            return None
        return (account, None)


class UserIdScheme(OpenApiAuthenticationExtension):
    target_class = "api.authentication.UserIdAuthentication"
    name = "XUserId"

    def get_security_definition(self, auto_schema):
        return {
            "type": "apiKey",
            "in": "header",
            "name": "X-User-Id",
            "description": "Идентификатор учётной записи из ответа POST /api/auth/login",
        }
