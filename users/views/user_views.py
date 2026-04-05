from django.contrib.auth import get_user_model
from rest_framework import viewsets

from users.permissions.role_permissions import IsAdmin
from users.serializers.user_serializers import UserCreateSerializer, UserSerializer

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("id")
    permission_classes = [IsAdmin]

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        return UserSerializer
