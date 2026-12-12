from django.http import JsonResponse

from api.models import User

# Вход и документация открыты. Остальные пути /api требуют X-User-Id.
PUBLIC_PATHS = {"/api/auth/login"}
PUBLIC_PREFIXES = ("/api/docs", "/api/schema")


def _forbidden(message):
    return JsonResponse(
        {"error": {"code": "FORBIDDEN", "message": message}},
        status=403,
        json_dumps_params={"ensure_ascii": False},
    )


class ForbiddenMiddleware:
    """403 FORBIDDEN: нет учётной записи, либо роль user вызывает /api/admin."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if not path.startswith("/api") or path.startswith(PUBLIC_PREFIXES) or path in PUBLIC_PATHS:
            return self.get_response(request)

        raw = request.headers.get("X-User-Id", "").strip()
        if not raw.isdecimal():
            print(f"403 {path} нет X-User-Id")
            return _forbidden("Передайте заголовок X-User-Id с идентификатором учётной записи")

        account = User.objects.filter(pk=int(raw)).first()
        if account is None:
            print(f"403 {path} неизвестный пользователь")
            return _forbidden("Учётная запись не найдена")

        if path.startswith("/api/admin") and account.role != "admin":
            print(f"403 {path} роль {account.role}")
            return _forbidden("Недостаточно прав. Нужна роль admin")

        request.account = account
        return self.get_response(request)
