"""无需 Postman 的接口自检：python smoke_test.py [BASE_URL]。"""

import json
import sys
import urllib.error
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"


def call(path, method="GET", body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Token {token}")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode()
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode()
        return exc.code, json.loads(raw) if raw else None


login_status, login = call(
    "/api/auth/login/", "POST", {"username": "ckadmin", "password": "123456"}
)
print("login:", login_status, login.get("user") if login else None)
token = login["token"]

status, stock = call("/api/stock/", token=token)
row = next(r for r in stock if r["product"]["sku"] == "SKU-001" and r["warehouse"]["name"] == "Склад №1")
print("stock before:", row["qty"])

status, data = call(
    "/api/movements/", "POST",
    {"type": "IN", "productId": row["product"]["id"], "warehouseId": row["warehouse"]["id"], "qty": 10},
    token=token,
)
print("IN:", status, "new qty:", data["stock"]["qty"] if status == 201 else data)

status, data = call(
    "/api/movements/", "POST",
    {"type": "OUT", "productId": row["product"]["id"], "warehouseId": row["warehouse"]["id"],
     "qty": data["stock"]["qty"] + 5},
    token=token,
)
print("OUT too much:", status, data)

status, data = call(
    "/api/movements/", "POST",
    {"type": "OUT", "productId": row["product"]["id"], "warehouseId": row["warehouse"]["id"],
     "qty": data["stock"]["qty"] - 2 if False else row["qty"] + 10 - 155},
    token=token,
)
print("OUT 155:", status, data if status != 201 else data["stock"]["qty"])

status, alerts = call("/api/stock/alerts/", token=token)
print("alerts:", status, len(alerts), [(a["product"]["name"], a["qty"], a["threshold"]) for a in alerts])
