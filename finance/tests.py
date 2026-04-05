from datetime import date

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from finance.models import FinancialRecord, TransactionType
from users.models import UserRole

User = get_user_model()


class FinancialRecordPermissionTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin", password="pass12345", role=UserRole.ADMIN)
        self.analyst = User.objects.create_user(username="analyst", password="pass12345", role=UserRole.ANALYST)
        self.viewer = User.objects.create_user(username="viewer", password="pass12345", role=UserRole.VIEWER)
        self.list_url = reverse("records-list")

    def test_admin_can_create_record(self):
        self.client.force_authenticate(user=self.admin)
        payload = {
            "amount": "1000.00",
            "type": TransactionType.INCOME,
            "category": "Salary",
            "date": date.today(),
            "notes": "Monthly salary",
        }
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(FinancialRecord.objects.count(), 1)

    def test_analyst_cannot_create_record(self):
        self.client.force_authenticate(user=self.analyst)
        payload = {
            "amount": "1000.00",
            "type": TransactionType.INCOME,
            "category": "Salary",
            "date": date.today(),
            "notes": "Monthly salary",
        }
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_viewer_cannot_list_records(self):
        self.client.force_authenticate(user=self.viewer)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
