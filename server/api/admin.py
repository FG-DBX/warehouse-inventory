from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Movement, Product, Stock, User, Warehouse


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("id", "username", "first_name", "role", "is_active", "is_staff")
    list_filter = ("role", "is_active", "is_staff")
    fieldsets = BaseUserAdmin.fieldsets + (("Роль", {"fields": ("role",)}),)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "sku", "price", "unit", "threshold")
    search_fields = ("name", "sku", "category")
    list_filter = ("category",)


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "address", "manager", "phone")
    search_fields = ("name", "address", "manager")


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "warehouse", "qty", "updated_at")
    list_select_related = ("product", "warehouse")
    list_filter = ("warehouse",)
    search_fields = ("product__name", "product__sku")


@admin.register(Movement)
class MovementAdmin(admin.ModelAdmin):
    list_display = ("id", "type", "product", "warehouse", "qty", "operator", "created_at")
    list_select_related = ("product", "warehouse", "operator")
    list_filter = ("type", "warehouse", "created_at")
    search_fields = ("product__name", "party")
    date_hierarchy = "created_at"
