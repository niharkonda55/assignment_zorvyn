from django.contrib.auth.models import AbstractUser
from django.db import models


class UserRole(models.TextChoices):
    VIEWER = "viewer", "Viewer"
    ANALYST = "analyst", "Analyst"
    ADMIN = "admin", "Admin"


class User(AbstractUser):
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.VIEWER,
    )
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"
