from rest_framework.routers import DefaultRouter

from api.views import (
    AdminConversionViewSet,
    AdminUserViewSet,
    ConversionViewSet,
    ConvertViewSet,
    LoginViewSet,
)

router = DefaultRouter(trailing_slash=False)
router.include_root_view = False
router.include_format_suffixes = False
router.register("auth/login", LoginViewSet, basename="login")
router.register("convert", ConvertViewSet, basename="convert")
router.register("conversions", ConversionViewSet, basename="conversion")
router.register("admin/users", AdminUserViewSet, basename="admin-user")
router.register("admin/conversions", AdminConversionViewSet, basename="admin-conversion")

urlpatterns = router.urls
