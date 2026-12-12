from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Movement, Product, Stock, User, Warehouse
from .permissions import IsAdminRole
from .serializers import (
    MovementSerializer,
    ProductSerializer,
    StockSerializer,
    UserSerializer,
    WarehouseSerializer,
)


class LoginView(APIView):
    """POST /api/auth/login/ —— {username, password} → {token, user}。"""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        username = (request.data.get("username") or request.data.get("login") or "").strip()
        password = request.data.get("password") or ""

        user = User.objects.filter(username__iexact=username).first()
        if user is None or not user.check_password(password):
            return Response(
                {"error": "Неверный логин или пароль", "code": "BAD_CREDENTIALS"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not user.is_active:
            return Response(
                {"error": "Учётная запись заблокирована", "code": "ACCOUNT_BLOCKED"},
                status=status.HTTP_403_FORBIDDEN,
            )

        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "user": UserSerializer(user).data})


class MeView(APIView):
    """GET /api/auth/me/ —— 当前登录用户。"""

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def destroy(self, request, *args, **kwargs):
        product = self.get_object()
        if Movement.objects.filter(product=product).exists() or Stock.objects.filter(
            product=product, qty__gt=0
        ).exists():
            return Response(
                {"error": "Товар используется в операциях — удаление невозможно"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().destroy(request, *args, **kwargs)


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.all()
    serializer_class = WarehouseSerializer

    def destroy(self, request, *args, **kwargs):
        warehouse = self.get_object()
        if Movement.objects.filter(warehouse=warehouse).exists() or Stock.objects.filter(
            warehouse=warehouse, qty__gt=0
        ).exists():
            return Response(
                {"error": "На складе есть остатки — удаление невозможно"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().destroy(request, *args, **kwargs)


class StockViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = StockSerializer

    def get_queryset(self):
        qs = Stock.objects.select_related("product", "warehouse")
        product_id = self.request.query_params.get("productId") or self.request.query_params.get(
            "product"
        )
        warehouse_id = self.request.query_params.get("warehouseId") or self.request.query_params.get(
            "warehouse"
        )
        if product_id:
            qs = qs.filter(product_id=product_id)
        if warehouse_id:
            qs = qs.filter(warehouse_id=warehouse_id)
        return qs

    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def alerts(self, request):
        """预警为派生数据：库存小于商品的最小阈值。"""
        rows = (
            Stock.objects.select_related("product", "warehouse")
            .filter(qty__lt=F("product__threshold"))
            .order_by("qty")
        )
        data = [
            {
                "id": f"{row.product_id}:{row.warehouse_id}",
                "product": ProductSerializer(row.product).data,
                "warehouse": WarehouseSerializer(row.warehouse).data,
                "qty": row.qty,
                "threshold": row.product.threshold,
                "at": row.updated_at,
            }
            for row in rows
        ]
        return Response(data)


class MovementViewSet(viewsets.ModelViewSet):
    queryset = Movement.objects.select_related("product", "warehouse", "operator")
    serializer_class = MovementSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        type_ = self.request.query_params.get("type")
        product_id = self.request.query_params.get("productId")
        warehouse_id = self.request.query_params.get("warehouseId")
        if type_ in ("IN", "OUT"):
            qs = qs.filter(type=type_)
        if product_id:
            qs = qs.filter(product_id=product_id)
        if warehouse_id:
            qs = qs.filter(warehouse_id=warehouse_id)
        return qs

    def create(self, request, *args, **kwargs):
        """办理入库/出库：单事务、校验库存，库存不足返回 409。"""
        # CamelCaseJSONParser 会把请求键转成 snake_case，因此两种写法都读取。
        data = request.data
        type_ = data.get("type")
        product_id = data.get("productId") or data.get("product_id")
        warehouse_id = data.get("warehouseId") or data.get("warehouse_id")
        try:
            qty = int(data.get("qty") or 0)
        except (TypeError, ValueError):
            qty = 0

        if type_ not in ("IN", "OUT"):
            return Response({"error": "Некорректный тип операции"}, status=400)
        if qty <= 0:
            return Response({"error": "Некорректное количество"}, status=400)
        if not product_id or not warehouse_id:
            return Response({"error": "Не выбран товар или склад"}, status=400)

        product = get_object_or_404(Product, pk=product_id)
        warehouse = get_object_or_404(Warehouse, pk=warehouse_id)
        party = (request.data.get("party") or "").strip()
        note = (request.data.get("note") or "").strip()

        with transaction.atomic():
            stock, _ = Stock.objects.select_for_update().get_or_create(
                product=product, warehouse=warehouse, defaults={"qty": 0}
            )
            if type_ == "OUT" and qty > stock.qty:
                return Response(
                    {
                        "error": "Недостаточно запаса",
                        "code": "INSUFFICIENT_STOCK",
                        "available": stock.qty,
                    },
                    status=status.HTTP_409_CONFLICT,
                )
            stock.qty = stock.qty + qty if type_ == "IN" else stock.qty - qty
            stock.save()

            movement = Movement.objects.create(
                type=type_,
                product=product,
                warehouse=warehouse,
                qty=qty,
                party=party,
                note=note,
                operator=request.user,
            )

        return Response(
            {
                "movement": MovementSerializer(movement).data,
                "stock": StockSerializer(stock).data,
            },
            status=status.HTTP_201_CREATED,
        )


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer
    permission_classes = [IsAdminRole]

    def destroy(self, request, *args, **kwargs):
        return Response({"error": "Удаление пользователей не поддерживается"}, status=400)

    @action(detail=True, methods=["post"])
    def toggle(self, request, pk=None):
        user = self.get_object()
        if user.pk == request.user.pk:
            return Response(
                {"error": "Нельзя заблокировать собственную запись"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if user.is_superuser:
            return Response({"error": "Нельзя блокировать суперпользователя"}, status=400)
        user.is_active = not user.is_active
        user.save(update_fields=["is_active"])
        return Response(UserSerializer(user).data)
