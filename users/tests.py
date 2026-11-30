from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

User = get_user_model()


class AuthenticationTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register_creates_user_with_hashed_password(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "ana",
                "email": "ana@example.com",
                "password": "StrongPass!234",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username="ana")
        self.assertTrue(user.check_password("StrongPass!234"))

    def test_login_returns_jwt_tokens(self):
        User.objects.create_user(
            username="ana",
            email="ana@example.com",
            password="StrongPass!234",
        )

        response = self.client.post(
            "/api/auth/login/",
            {"username": "ana", "password": "StrongPass!234"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
