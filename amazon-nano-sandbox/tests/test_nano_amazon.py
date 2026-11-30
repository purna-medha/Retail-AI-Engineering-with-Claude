"""Run with: uv run python -m unittest discover -s tests -v"""

import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import unittest

from fastapi.testclient import TestClient
from sqlmodel import Session, delete


class NanoAmazonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        database = Path(cls.temp.name) / "shop.db"
        previous_url = os.environ.get("AMAZON_DATABASE_URL")
        os.environ["AMAZON_DATABASE_URL"] = f"sqlite:///{database}"
        module_path = Path(__file__).resolve().parents[1] / "nano-amazon.py"
        spec = importlib.util.spec_from_file_location("nano_amazon", module_path)
        cls.shop = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = cls.shop
        try:
            spec.loader.exec_module(cls.shop)
        finally:
            if previous_url is None:
                os.environ.pop("AMAZON_DATABASE_URL", None)
            else:
                os.environ["AMAZON_DATABASE_URL"] = previous_url

    def setUp(self):
        with Session(self.shop.engine) as db:
            db.exec(delete(self.shop.Order))
            db.exec(delete(self.shop.Product))
            db.commit()
        self.shop.seed_data()
        self.client = TestClient(self.shop.app)

    def tearDown(self):
        self.client.close()
        self.shop.db.close()

    @classmethod
    def tearDownClass(cls):
        cls.shop.engine.dispose()
        cls.temp.cleanup()

    def products(self):
        return {p["id"]: p for p in self.client.get("/products").json()}

    def test_order_total_uses_catalogue_price_and_reduces_stock(self):
        before = self.products()["P101"]["stock"]
        response = self.client.post("/orders", json={"product_id": "P101", "quantity": 2})
        self.assertEqual(response.status_code, 200)
        order = response.json()
        self.assertEqual(order["total"], 1000)
        self.assertEqual(order["status"], "PLACED")
        self.assertEqual(self.products()["P101"]["stock"], before - 2)
        self.assertEqual(self.client.get(f'/orders/{order["id"]}').json(), order)

    def test_out_of_stock_order_does_not_change_inventory_or_orders(self):
        before = self.client.get("/orders").json()
        response = self.client.post("/orders", json={"product_id": "P105", "quantity": 1})
        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.products()["P105"]["stock"], 0)
        self.assertEqual(self.client.get("/orders").json(), before)

    def test_cancellation_restores_stock_only_once(self):
        before = self.products()["P101"]["stock"]
        order = self.client.post("/orders", json={"product_id": "P101", "quantity": 2}).json()
        for _ in range(2):
            response = self.client.post(f'/orders/{order["id"]}/cancel')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["status"], "CANCELLED")
            self.assertEqual(self.products()["P101"]["stock"], before)

    def test_shipped_and_delivered_orders_cannot_be_cancelled(self):
        before = self.products()
        for order_id in ("ORD102", "ORD103"):
            self.assertEqual(self.client.post(f"/orders/{order_id}/cancel").status_code, 409)
        self.assertEqual(self.products(), before)

    def test_invalid_quantity_is_rejected_without_mutation(self):
        before = self.client.get("/orders").json()
        for quantity in (0, -1, 1.5, True, "2"):
            response = self.client.post("/orders", json={"product_id": "P101", "quantity": quantity})
            self.assertEqual(response.status_code, 422, quantity)
        self.assertEqual(self.client.get("/orders").json(), before)

    def test_unknown_products_and_orders_are_rejected(self):
        self.assertEqual(self.client.post("/orders", json={"product_id": "UNKNOWN", "quantity": 1}).status_code, 404)
        self.assertEqual(self.client.get("/orders/UNKNOWN").status_code, 404)
        self.assertEqual(self.client.post("/orders/UNKNOWN/cancel").status_code, 404)

    def test_client_cannot_override_price_customer_or_status(self):
        for extra in ({"total": 1}, {"customer": "Bob"}, {"status": "DELIVERED"}):
            response = self.client.post("/orders", json={"product_id": "P101", "quantity": 1, **extra})
            self.assertEqual(response.status_code, 422)

    def test_startup_preserves_existing_orders_and_stock(self):
        self.client.post("/orders", json={"product_id": "P101", "quantity": 1})
        before = self.client.get("/orders").json()
        before_stock = self.products()
        self.shop.seed_data()  # Same seed function invoked at application startup.
        self.assertEqual(self.client.get("/orders").json(), before)
        self.assertEqual(self.products(), before_stock)
        self.assertEqual(len(before_stock), 5)


if __name__ == "__main__":
    unittest.main()
