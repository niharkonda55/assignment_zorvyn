from rest_framework.permissions import BasePermission

from users.models import UserRole


def _is_super_admin(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_superuser or user.role == UserRole.ADMIN))


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return _is_super_admin(request.user)


class IsAnalystOrAdmin(BasePermission):
    def has_permission(self, request, view):
        if _is_super_admin(request.user):
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in [UserRole.ANALYST, UserRole.ADMIN]
        )


class CanViewDashboard(BasePermission):
    def has_permission(self, request, view):
        if _is_super_admin(request.user):
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in [UserRole.VIEWER, UserRole.ANALYST, UserRole.ADMIN]
        )
