from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.TextChoices):
    ADMIN = "admin", "Администратор"
    CLERK = "clerk", "Кладовщик"


class User(AbstractUser):
    """带角色的用户；封禁账号使用 Django 自带的 is_active 字段。"""

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.CLERK)

    @property
    def is_admin_role(self) -> bool:
        return self.role == Role.ADMIN or self.is_superuser

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"


class Product(models.Model):
    name = models.CharField(max_length=120)
    sku = models.CharField(max_length=40, unique=True)
    price = models.IntegerField(default=0)
    category = models.CharField(max_length=80, blank=True)
    unit = models.CharField(max_length=20, default="шт")
    threshold = models.IntegerField(default=0)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.sku})"


class Warehouse(models.Model):
    name = models.CharField(max_length=120, unique=True)
    address = models.CharField(max_length=200, blank=True)
    manager = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=40, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Stock(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="stock")
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name="stock")
    qty = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("product", "warehouse")
        ordering = ["product__name", "warehouse__name"]

    def __str__(self):
        return f"{self.product} @ {self.warehouse}: {self.qty}"


class Movement(models.Model):
    class Type(models.TextChoices):
        IN = "IN", "Приход"
        OUT = "OUT", "Расход"

    type = models.CharField(max_length=3, choices=Type.choices)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="movements")
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT, related_name="movements")
    qty = models.PositiveIntegerField()
    party = models.CharField(max_length=200, blank=True, help_text="Поставщик или получатель")
    note = models.TextField(blank=True)
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="movements"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.type} {self.qty} {self.product} @ {self.warehouse}"
