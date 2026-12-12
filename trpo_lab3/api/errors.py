from rest_framework.views import exception_handler


STATUS_MESSAGES = {
    400: ("VALIDATION_ERROR", "Переданные данные не прошли проверку"),
    401: ("UNAUTHORIZED", "Нужна авторизация"),
    403: ("FORBIDDEN", "Недостаточно прав"),
    404: ("NOT_FOUND", "Ресурс не найден"),
    405: ("METHOD_NOT_ALLOWED", "Метод не поддерживается"),
}


def error_body(code, message, **extra):
    payload = {"code": code, "message": message}
    payload.update(extra)
    return {"error": payload}


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None
    code, message = STATUS_MESSAGES.get(response.status_code, ("ERROR", "Запрос отклонён"))
    response.data = error_body(code, message, details=response.data)
    return response
