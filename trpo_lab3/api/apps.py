from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = "django.db.models.AutoField"
    name = "api"

    def ready(self):
        # Регистрирует схему заголовка X-User-Id в OpenAPI.
        import api.authentication  # noqa: F401
