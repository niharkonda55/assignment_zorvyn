from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from finance.models import FinancialRecord, TransactionType
from users.models import UserRole

User = get_user_model()


class DashboardSummaryTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin2", password="pass12345", role=UserRole.ADMIN)
        self.viewer = User.objects.create_user(username="viewer2", password="pass12345", role=UserRole.VIEWER)
        self.url = reverse("dashboard-summary")
        FinancialRecord.objects.create(
            amount=Decimal("3000.00"),
            type=TransactionType.INCOME,
            category="Salary",
            date=date.today(),
            created_by=self.admin,
        )
        FinancialRecord.objects.create(
            amount=Decimal("500.00"),
            type=TransactionType.EXPENSE,
            category="Rent",
            date=date.today(),
            created_by=self.admin,
        )

    def test_viewer_can_access_dashboard_summary(self):
        self.client.force_authenticate(user=self.viewer)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_income"], "3000.00")
        self.assertEqual(response.data["total_expenses"], "500.00")
        self.assertEqual(response.data["net_balance"], "2500.00")
