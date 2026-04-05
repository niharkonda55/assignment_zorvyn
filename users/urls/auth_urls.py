from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from users.views.auth_views import LoginView

urlpatterns = [
    path("login", LoginView.as_view(), name="login"),
    path("refresh", TokenRefreshView.as_view(), name="token_refresh"),
]
