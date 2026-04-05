from rest_framework import serializers


class DashboardSummarySerializer(serializers.Serializer):
    total_income = serializers.DecimalField(max_digits=14, decimal_places=2)
    total_expenses = serializers.DecimalField(max_digits=14, decimal_places=2)
    net_balance = serializers.DecimalField(max_digits=14, decimal_places=2)
    category_totals = serializers.ListField()
    recent_transactions = serializers.ListField()
    monthly_trends = serializers.ListField()
