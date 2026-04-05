from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets
from rest_framework.permissions import IsAuthenticated

from finance.serializers.record_serializers import (
    FinancialRecordAdminSerializer,
    FinancialRecordSerializer,
)
from finance.services.record_service import list_active_records, soft_delete_record
from users.models import UserRole
from users.permissions.role_permissions import IsAdmin, IsAnalystOrAdmin


class FinancialRecordViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["date", "category", "type"]
    search_fields = ["category", "notes"]
    ordering_fields = ["date", "amount", "created_at"]
    ordering = ["-date", "-created_at"]

    def get_queryset(self):
        return list_active_records()

    def get_serializer_class(self):
        user = self.request.user
        is_admin = bool(
            user
            and user.is_authenticated
            and (getattr(user, "is_superuser", False) or getattr(user, "role", None) == UserRole.ADMIN)
        )
        if self.action in ("create", "update", "partial_update") and is_admin:
            return FinancialRecordAdminSerializer
        return FinancialRecordSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated(), IsAnalystOrAdmin()]
        return [IsAuthenticated(), IsAdmin()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def perform_destroy(self, instance):
        soft_delete_record(instance)
