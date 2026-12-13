from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Category, Product, StockMovement

User = get_user_model()


class InventoryApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="ana", password="StrongPass!234"
        )
        self.client.force_authenticate(self.user)
        self.category = Category.objects.create(name="Bebidas")

    def test_create_product(self):
        response = self.client.post(
            "/api/products/",
            {
                "name": "Agua",
                "sku": "AGUA-001",
                "category": self.category.id,
                "price": "1.50",
                "stock": 10,
                "min_stock": 2,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Product.objects.get(sku="AGUA-001").stock, 10)

    def test_movement_updates_stock_and_rejects_insufficient_out(self):
        product = Product.objects.create(
            name="Agua",
            sku="AGUA-001",
            category=self.category,
            price="1.50",
            stock=5,
            min_stock=2,
        )
        response = self.client.post(
            "/api/stock-movements/",
            {
                "product": product.id,
                "movement_type": "OUT",
                "quantity": 3,
                "reason": "Venta",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        product.refresh_from_db()
        self.assertEqual(product.stock, 2)
        self.assertEqual(StockMovement.objects.count(), 1)

        response = self.client.post(
            "/api/stock-movements/",
            {
                "product": product.id,
                "movement_type": "OUT",
                "quantity": 3,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        product.refresh_from_db()
        self.assertEqual(product.stock, 2)
        self.assertEqual(StockMovement.objects.count(), 1)

    def test_low_stock_endpoint_lists_products_at_minimum(self):
        Product.objects.create(
            name="Agua",
            sku="AGUA-001",
            category=self.category,
            price="1.50",
            stock=2,
            min_stock=2,
        )
        Product.objects.create(
            name="Jugo",
            sku="JUGO-001",
            category=self.category,
            price="2.00",
            stock=5,
            min_stock=2,
        )

        response = self.client.get("/api/products/low-stock/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["sku"], "AGUA-001")

    def test_category_includes_product_count(self):
        Product.objects.create(
            name="Agua",
            sku="AGUA-001",
            category=self.category,
            price="1.50",
            stock=10,
            min_stock=2,
        )

        response = self.client.get("/api/categories/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"][0]["products_count"], 1)

    def test_categories_are_paginated_after_twenty_results(self):
        for index in range(20):
            Category.objects.create(name=f"Categoría {index:02d}")

        response = self.client.get("/api/categories/?page=2")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 21)
        self.assertEqual(len(response.data["results"]), 1)

    def test_page_size_can_be_requested_up_to_the_maximum(self):
        Category.objects.bulk_create(
            Category(name=f"Categoría {index:03d}") for index in range(210)
        )

        response = self.client.get("/api/categories/?page_size=100")
        self.assertEqual(len(response.data["results"]), 100)

        response = self.client.get("/api/categories/?page_size=5000")
        self.assertEqual(len(response.data["results"]), 200)

    def test_products_can_be_filtered_by_category(self):
        other_category = Category.objects.create(name="Lácteos")
        Product.objects.create(
            name="Agua",
            sku="AGUA-001",
            category=self.category,
            price="1.50",
            stock=10,
            min_stock=2,
        )
        Product.objects.create(
            name="Leche",
            sku="LECHE-001",
            category=other_category,
            price="2.50",
            stock=8,
            min_stock=2,
        )

        response = self.client.get(
            f"/api/products/?category={self.category.id}"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["sku"], "AGUA-001")

