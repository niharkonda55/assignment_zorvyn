from rest_framework import serializers

from finance.models import FinancialRecord, TransactionType


class FinancialRecordSerializer(serializers.ModelSerializer):
    """Read/list/detail for analyst and admin — does not expose `is_deleted`."""

    created_by_username = serializers.CharField(source="created_by.username", read_only=True)

    class Meta:
        model = FinancialRecord
        fields = [
            "id",
            "amount",
            "type",
            "category",
            "date",
            "notes",
            "created_by",
            "created_by_username",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "created_by_username", "created_at", "updated_at"]

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than 0.")
        return value

    def validate_type(self, value):
        if value not in TransactionType.values:
            raise serializers.ValidationError("Type must be either income or expense.")
        return value


class FinancialRecordAdminSerializer(FinancialRecordSerializer):
    """Admin create/update — includes `is_deleted` for explicit control if needed."""

    class Meta(FinancialRecordSerializer.Meta):
        fields = FinancialRecordSerializer.Meta.fields + ["is_deleted"]
        read_only_fields = ["id", "created_by", "created_by_username", "created_at", "updated_at"]
