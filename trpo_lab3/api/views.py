from drf_spectacular.utils import OpenApiExample, OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from api.authentication import verify_password
from api.errors import error_body
from api.models import Conversion, User
from api.serializers import (
    AccountListSerializer,
    AccountSerializer,
    AdminConversionListSerializer,
    AdminConversionSerializer,
    ConversionListSerializer,
    ConversionSerializer,
    ConvertRequestSerializer,
    ConvertResponseSerializer,
    ErrorSerializer,
    LoginRequestSerializer,
    LoginResponseSerializer,
)
from server import convert

FORBIDDEN = OpenApiResponse(
    ErrorSerializer,
    description=(
        "Middleware ForbiddenMiddleware. Код FORBIDDEN. "
        "Нет заголовка X-User-Id, идентификатор не найден, "
        "либо роль user вызывает путь /api/admin."
    ),
)
TOO_MANY = OpenApiResponse(
    ErrorSerializer,
    description=(
        "Middleware RateLimitMiddleware. Код TOO_MANY_REQUESTS. "
        "Больше 5 запросов за 60 секунд с одного IP. "
        "В теле есть retry_after, в ответе заголовок Retry-After."
    ),
)
VALIDATION = OpenApiResponse(
    ErrorSerializer,
    description="Код VALIDATION_ERROR. Пустое число, основание вне диапазона 2–16 или недопустимая цифра.",
)
LOGIN_VALIDATION = OpenApiResponse(
    ErrorSerializer,
    description="Код VALIDATION_ERROR. Не переданы поля username или password.",
)


class LoginViewSet(ViewSet):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="login",
        tags=["auth"],
        summary="Вход",
        description="Проверяет имя и пароль. Пароль в ответе не возвращается. Идентификатор id передают в заголовке X-User-Id.",
        request=LoginRequestSerializer,
        responses={
            200: OpenApiResponse(LoginResponseSerializer, description="Учётная запись найдена, пароль верный"),
            400: LOGIN_VALIDATION,
            401: OpenApiResponse(ErrorSerializer, description="Код UNAUTHORIZED. Неверное имя или пароль"),
            429: TOO_MANY,
        },
        examples=[
            OpenApiExample(
                "Администратор",
                value={"username": "admin", "password": "admin123"},
                request_only=True,
            ),
            OpenApiExample(
                "Успешный вход",
                value={"data": {"id": 1, "username": "admin", "role": "admin"}},
                response_only=True,
                status_codes=["200"],
            ),
        ],
    )
    def create(self, request):
        serializer = LoginRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        account = User.objects.filter(username=serializer.validated_data["username"]).first()
        if account is None or not verify_password(serializer.validated_data["password"], account.password_hash):
            return Response(
                error_body("UNAUTHORIZED", "Неверное имя или пароль"),
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response({"data": AccountSerializer(account).data})


class ConvertViewSet(ViewSet):
    @extend_schema(
        operation_id="convert",
        tags=["convert"],
        summary="Перевести число",
        description="Переводит число из основания p в основание q и сохраняет запись в converter.conversions.",
        request=ConvertRequestSerializer,
        responses={
            201: OpenApiResponse(ConvertResponseSerializer, description="Перевод выполнен и сохранён"),
            400: VALIDATION,
            403: FORBIDDEN,
            429: TOO_MANY,
        },
        examples=[
            OpenApiExample(
                "FF из 16 в 2",
                value={"number": "FF", "p": 16, "q": 2},
                request_only=True,
            ),
        ],
    )
    def create(self, request):
        if request.user is None:
            return Response(error_body("FORBIDDEN", "Недостаточно прав"), status=status.HTTP_403_FORBIDDEN)
        serializer = ConvertRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        number = serializer.validated_data["number"]
        source_base = serializer.validated_data["p"]
        target_base = serializer.validated_data["q"]
        try:
            result = convert(number, source_base, target_base)
        except ValueError as error:
            return Response(error_body("VALIDATION_ERROR", str(error)), status=status.HTTP_400_BAD_REQUEST)
        row = Conversion.objects.create(
            user=request.user,
            source_number=number,
            source_base=source_base,
            target_base=target_base,
            result=result,
        )
        return Response({"data": ConversionSerializer(row).data}, status=status.HTTP_201_CREATED)


class ConversionViewSet(ViewSet):
    @extend_schema(
        operation_id="listMyConversions",
        tags=["convert"],
        summary="Мои переводы",
        description="История переводов учётной записи из заголовка X-User-Id.",
        responses={
            200: OpenApiResponse(ConversionListSerializer, description="Список переводов этой учётной записи"),
            403: FORBIDDEN,
            429: TOO_MANY,
        },
    )
    def list(self, request):
        if request.user is None:
            return Response(error_body("FORBIDDEN", "Недостаточно прав"), status=status.HTTP_403_FORBIDDEN)
        rows = Conversion.objects.filter(user=request.user).order_by("id")
        return Response({"data": ConversionSerializer(rows, many=True).data})


class AdminUserViewSet(ViewSet):
    @extend_schema(
        operation_id="listUsers",
        tags=["admin"],
        summary="Список учётных записей",
        description="Только роль admin. Пароли не возвращаются.",
        responses={
            200: OpenApiResponse(AccountListSerializer, description="Все учётные записи"),
            403: FORBIDDEN,
            429: TOO_MANY,
        },
    )
    def list(self, request):
        if request.user is None or request.user.role != "admin":
            return Response(error_body("FORBIDDEN", "Недостаточно прав"), status=status.HTTP_403_FORBIDDEN)
        rows = User.objects.order_by("id")
        return Response({"data": AccountSerializer(rows, many=True).data})


class AdminConversionViewSet(ViewSet):
    @extend_schema(
        operation_id="listAllConversions",
        tags=["admin"],
        summary="Все переводы",
        description="Только роль admin. В каждой строке есть имя учётной записи.",
        responses={
            200: OpenApiResponse(AdminConversionListSerializer, description="Переводы всех учётных записей"),
            403: FORBIDDEN,
            429: TOO_MANY,
        },
    )
    def list(self, request):
        if request.user is None or request.user.role != "admin":
            return Response(error_body("FORBIDDEN", "Недостаточно прав"), status=status.HTTP_403_FORBIDDEN)
        rows = Conversion.objects.select_related("user").order_by("id")
        return Response({"data": AdminConversionSerializer(rows, many=True).data})
