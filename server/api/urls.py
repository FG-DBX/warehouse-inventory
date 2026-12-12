from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    LoginView,
    MeView,
    MovementViewSet,
    ProductViewSet,
    StockViewSet,
    UserViewSet,
    WarehouseViewSet,
)

router = DefaultRouter()
router.register("products", ProductViewSet)
router.register("warehouses", WarehouseViewSet)
router.register("stock", StockViewSet, basename="stock")
router.register("movements", MovementViewSet, basename="movement")
router.register("users", UserViewSet)

urlpatterns = [
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/me/", MeView.as_view(), name="me"),
    path("", include(router.urls)),
]
