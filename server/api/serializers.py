from rest_framework import serializers

from .models import Movement, Product, Stock, User, Warehouse


class UserSerializer(serializers.ModelSerializer):
    """移动端期望的字段格式：name / login / role / active。"""

    name = serializers.CharField(source="first_name")
    login = serializers.CharField(source="username")
    active = serializers.BooleanField(source="is_active", read_only=True)
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ("id", "name", "login", "password", "role", "active")

    def create(self, validated_data):
        password = validated_data.pop("password", "") or "123456"
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", "")
        for key, value in validated_data.items():
            setattr(instance, key, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ("id", "name", "sku", "price", "category", "unit", "threshold")


class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = ("id", "name", "address", "manager", "phone")


class StockSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    warehouse = WarehouseSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True, required=False)
    warehouse_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = Stock
        fields = (
            "id", "product", "warehouse", "qty", "updated_at",
            "product_id", "warehouse_id",
        )
        read_only_fields = ("updated_at",)


class MovementSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    warehouse = WarehouseSerializer(read_only=True)
    operator = serializers.SerializerMethodField()
    product_id = serializers.IntegerField(write_only=True)
    warehouse_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Movement
        fields = (
            "id", "type", "product", "warehouse", "qty", "party", "note",
            "operator", "created_at", "product_id", "warehouse_id",
        )
        read_only_fields = ("created_at",)

    def get_operator(self, obj):
        if not obj.operator:
            return None
        return {"id": obj.operator_id, "name": obj.operator.get_full_name() or obj.operator.username}


class MovementCreateSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=Movement.Type.choices)
    productId = serializers.IntegerField()
    warehouseId = serializers.IntegerField()
    qty = serializers.IntegerField(min_value=1)
    party = serializers.CharField(required=False, allow_blank=True, default="")
    note = serializers.CharField(required=False, allow_blank=True, default="")
