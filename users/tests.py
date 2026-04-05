from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import UserRole

User = get_user_model()


class AuthTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="authuser", password="pass12345", role=UserRole.ADMIN)

    def test_login_returns_tokens(self):
        url = reverse("login")
        response = self.client.post(url, {"username": "authuser", "password": "pass12345"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)


class SuperuserPermissionCompatibilityTests(APITestCase):
    def setUp(self):
        self.super_user = User.objects.create_superuser(
            username="rootadmin",
            email="root@example.com",
            password="pass12345",
        )

    def test_superuser_can_access_records_list_even_without_role_admin(self):
        self.client.force_authenticate(user=self.super_user)
        response = self.client.get(reverse("records-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
