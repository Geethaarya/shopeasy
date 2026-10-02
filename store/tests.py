from django.test import TestCase
from django.urls import reverse
from .models import Category, Product

class ShopFlowTests(TestCase):
    def setUp(self):
        Category.objects.create(name="Men", slug="men")
        self.product = Product.objects.create(name="Test Shirt", description="A test product", price="499.00", image_url="https://example.com/shirt.jpg")

    def test_homepage_renders(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ShopEase")

    def test_add_and_update_cart(self):
        response = self.client.post(reverse("cart_add", args=[self.product.id]))
        self.assertRedirects(response, reverse("cart"))
        response = self.client.get(reverse("cart"))
        self.assertContains(response, "Test Shirt")
        self.client.post(reverse("cart_update", args=[self.product.id]), {"quantity": 0})
        self.assertNotContains(self.client.get(reverse("cart")), "Test Shirt")

    def test_category_toggle(self):
        category = Category.objects.get(slug="men")
        self.client.post(reverse("category_toggle"), {"category_id": category.id, "toggle_type": "maintenance", "under_maintenance": "on"})
        category.refresh_from_db()
        self.assertTrue(category.under_maintenance)
