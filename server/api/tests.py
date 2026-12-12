from django.test import TestCase
from rest_framework.test import APIClient

from .models import Movement, Product, Role, Stock, User, Warehouse


class WarehouseApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.clerk = User.objects.create_user(
            username="ckadmin", password="123456", first_name="Иван", role=Role.CLERK
        )
        self.admin = User.objects.create_user(
            username="admin", password="123456", first_name="Пётр", role=Role.ADMIN
        )
        self.blocked = User.objects.create_user(
            username="sdadmin", password="123456", first_name="Анна",
            role=Role.CLERK, is_active=False,
        )
        self.product = Product.objects.create(
            name="Товар A", sku="SKU-001", price=100, unit="шт", threshold=10
        )
        self.warehouse = Warehouse.objects.create(name="Склад №1")
        self.stock = Stock.objects.create(product=self.product, warehouse=self.warehouse, qty=150)

    def auth(self, user=None):
        resp = self.client.post(
            "/api/auth/login/",
            {"username": (user or self.clerk).username, "password": "123456"},
            format="json",
        )
        self.assertEqual(resp.status_code, 200, resp.data)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {resp.data['token']}")
        return resp

    def test_login_ok(self):
        resp = self.auth()
        self.assertEqual(resp.data["user"]["login"], "ckadmin")
        self.assertEqual(resp.data["user"]["role"], "clerk")

    def test_login_blocked(self):
        resp = self.client.post(
            "/api/auth/login/", {"username": "sdadmin", "password": "123456"}, format="json"
        )
        self.assertEqual(resp.status_code, 403)
        self.assertEqual(resp.data["code"], "ACCOUNT_BLOCKED")

    def test_stock_requires_token(self):
        resp = self.client.get("/api/stock/")
        self.assertIn(resp.status_code, (401, 403))

    def test_stock_list(self):
        self.auth()
        resp = self.client.get("/api/stock/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]["qty"], 150)
        self.assertEqual(resp.data[0]["product"]["name"], "Товар A")

    def test_movement_in_increases_stock(self):
        self.auth()
        resp = self.client.post(
            "/api/movements/",
            {"type": "IN", "productId": self.product.id,
             "warehouseId": self.warehouse.id, "qty": 20},
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.data)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.qty, 170)
        self.assertEqual(Movement.objects.count(), 1)

    def test_movement_out_insufficient(self):
        self.auth()
        resp = self.client.post(
            "/api/movements/",
            {"type": "OUT", "productId": self.product.id,
             "warehouseId": self.warehouse.id, "qty": 999},
            format="json",
        )
        self.assertEqual(resp.status_code, 409)
        self.assertEqual(resp.data["available"], 150)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.qty, 150)

    def test_movement_out_creates_alert(self):
        self.auth()
        resp = self.client.post(
            "/api/movements/",
            {"type": "OUT", "productId": self.product.id,
             "warehouseId": self.warehouse.id, "qty": 145},
            format="json",
        )
        self.assertEqual(resp.status_code, 201)
        alerts = self.client.get("/api/stock/alerts/")
        self.assertEqual(alerts.status_code, 200)
        self.assertEqual(len(alerts.data), 1)
        self.assertEqual(alerts.data[0]["qty"], 5)
        self.assertEqual(alerts.data[0]["threshold"], 10)

    def test_users_admin_only(self):
        self.auth()
        resp = self.client.get("/api/users/")
        self.assertEqual(resp.status_code, 403)

        self.auth(self.admin)
        resp = self.client.get("/api/users/")
        self.assertEqual(resp.status_code, 200)
