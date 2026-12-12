from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from api.models import Movement, Product, Role, Stock, User, Warehouse


class Command(BaseCommand):
    help = "Создаёт демонстрационные данные: 3 аккаунта, товары, склады, остатки, движения"

    @transaction.atomic
    def handle(self, *args, **options):
        users = [
            ("ckadmin", "Иван", Role.CLERK, True),
            ("admin", "Пётр", Role.ADMIN, True),
            ("sdadmin", "Анна", Role.CLERK, False),  # заблокирован
        ]
        for login, first_name, role, is_active in users:
            user, _ = User.objects.get_or_create(username=login)
            user.first_name = first_name
            user.role = role
            user.is_active = is_active
            user.is_staff = role == Role.ADMIN
            user.set_password("123456")
            user.save()
            self.stdout.write(f"  пользователь {login} / 123456 ({role})")

        products = [
            {"sku": "SKU-001", "name": "Товар A", "price": 100, "category": "Продукты",
             "unit": "шт", "threshold": 10},
            {"sku": "SKU-002", "name": "Товар Б", "price": 250, "category": "Напитки",
             "unit": "шт", "threshold": 15},
            {"sku": "SKU-003", "name": "Товар В", "price": 50, "category": "Сырьё",
             "unit": "кг", "threshold": 5},
        ]
        product_map = {}
        for data in products:
            obj, _ = Product.objects.update_or_create(sku=data["sku"], defaults=data)
            product_map[data["sku"]] = obj

        warehouses = [
            {"name": "Склад №1", "address": "ул. Гоголя, 10", "manager": "Иванов И.И.",
             "phone": "+7 999 123-45-67"},
            {"name": "Склад №2", "address": "ул. Мира, 55", "manager": "Петров П.П.",
             "phone": "+7 960 785-43-21"},
        ]
        warehouse_map = {}
        for data in warehouses:
            obj, _ = Warehouse.objects.update_or_create(name=data["name"], defaults=data)
            warehouse_map[data["name"]] = obj

        stock_rows = [
            ("SKU-001", "Склад №1", 150),
            ("SKU-002", "Склад №1", 80),
            ("SKU-001", "Склад №2", 200),
            ("SKU-002", "Склад №2", 8),   # ниже порога 15
            ("SKU-003", "Склад №2", 4),   # ниже порога 5
        ]
        for sku, wname, qty in stock_rows:
            Stock.objects.update_or_create(
                product=product_map[sku], warehouse=warehouse_map[wname], defaults={"qty": qty}
            )

        if not Movement.objects.exists():
            now = timezone.now()
            operator = User.objects.get(username="ckadmin")
            Movement.objects.create(
                type=Movement.Type.IN, product=product_map["SKU-001"],
                warehouse=warehouse_map["Склад №1"], qty=50, party="ООО «Поставка»",
                operator=operator, created_at=now - timedelta(hours=3),
            )
            Movement.objects.create(
                type=Movement.Type.OUT, product=product_map["SKU-002"],
                warehouse=warehouse_map["Склад №1"], qty=20, party="ООО «Ритейл»",
                operator=operator, created_at=now - timedelta(hours=4),
            )

        self.stdout.write(self.style.SUCCESS("Демо-данные готовы"))
