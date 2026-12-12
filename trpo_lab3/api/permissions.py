from rest_framework.permissions import BasePermission


class AccountRequired(BasePermission):
    """Заголовок X-User-Id обязателен. Сам ответ 403 отдаёт ForbiddenMiddleware."""

    def has_permission(self, request, view):
        return request.user is not None
