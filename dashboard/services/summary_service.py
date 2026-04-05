from decimal import Decimal

from django.db.models import Sum
from django.db.models.functions import TruncMonth

from finance.models import TransactionType
from finance.services.record_service import list_active_records


def get_dashboard_summary():
    queryset = list_active_records()

    total_income = queryset.filter(type=TransactionType.INCOME).aggregate(total=Sum("amount"))["total"] or Decimal(
        "0.00"
    )
    total_expenses = queryset.filter(type=TransactionType.EXPENSE).aggregate(total=Sum("amount"))[
        "total"
    ] or Decimal("0.00")
    net_balance = total_income - total_expenses

    category_totals = list(
        queryset.values("category", "type")
        .annotate(total=Sum("amount"))
        .order_by("-total", "category")
    )

    recent_transactions = list(
        queryset.values("id", "amount", "type", "category", "date", "notes", "created_by__username")[:5]
    )

    monthly_trends = list(
        queryset.annotate(month=TruncMonth("date"))
        .values("month", "type")
        .annotate(total=Sum("amount"))
        .order_by("month", "type")
    )

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "net_balance": net_balance,
        "category_totals": category_totals,
        "recent_transactions": recent_transactions,
        "monthly_trends": monthly_trends,
    }
