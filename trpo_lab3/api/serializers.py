from rest_framework import serializers

from api.models import Conversion, User


class LoginRequestSerializer(serializers.Serializer):
    username = serializers.CharField(help_text="Имя учётной записи")
    password = serializers.CharField(help_text="Пароль")


class ErrorBodySerializer(serializers.Serializer):
    code = serializers.CharField(help_text="Машинный код: VALIDATION_ERROR, UNAUTHORIZED, FORBIDDEN, TOO_MANY_REQUESTS")
    message = serializers.CharField(help_text="Текст ошибки")
    retry_after = serializers.IntegerField(required=False, help_text="Секунды до повтора. Только у ответа 429")
    details = serializers.JSONField(required=False, help_text="Какие поля не прошли проверку. Только у ответа 400")


class ErrorSerializer(serializers.Serializer):
    error = ErrorBodySerializer(help_text="Описание ошибки")


class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "role"]
        extra_kwargs = {
            "id": {"help_text": "Идентификатор учётной записи. Его передают в заголовке X-User-Id"},
            "username": {"help_text": "Имя учётной записи"},
            "role": {"help_text": "Роль: admin или user"},
        }


class LoginResponseSerializer(serializers.Serializer):
    data = AccountSerializer(help_text="Вошедшая учётная запись")


class AccountListSerializer(serializers.Serializer):
    data = AccountSerializer(many=True, help_text="Учётные записи")


class ConvertRequestSerializer(serializers.Serializer):
    number = serializers.CharField(help_text="Число в системе с основанием p. Цифры 0-9 и буквы A-F")
    p = serializers.IntegerField(min_value=2, max_value=16, help_text="Исходное основание P, от 2 до 16")
    q = serializers.IntegerField(min_value=2, max_value=16, help_text="Основание результата Q, от 2 до 16")

    def validate_number(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("пустая строка")
        return value


class ConversionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversion
        fields = ["id", "source_number", "source_base", "target_base", "result", "created_at"]
        extra_kwargs = {
            "id": {"help_text": "Идентификатор сохранённого перевода"},
            "source_number": {"help_text": "Исходная запись числа"},
            "source_base": {"help_text": "Основание P"},
            "target_base": {"help_text": "Основание Q"},
            "result": {"help_text": "Число в системе с основанием Q"},
            "created_at": {"help_text": "Момент сохранения, ISO 8601"},
        }


class ConvertResponseSerializer(serializers.Serializer):
    data = ConversionSerializer(help_text="Результат перевода")


class ConversionListSerializer(serializers.Serializer):
    data = ConversionSerializer(many=True, help_text="Переводы текущей учётной записи")


class AdminConversionSerializer(ConversionSerializer):
    username = serializers.CharField(
        source="user.username",
        read_only=True,
        help_text="Имя учётной записи, выполнившей перевод",
    )

    class Meta(ConversionSerializer.Meta):
        fields = ConversionSerializer.Meta.fields + ["username"]


class AdminConversionListSerializer(serializers.Serializer):
    data = AdminConversionSerializer(many=True, help_text="Все переводы")
