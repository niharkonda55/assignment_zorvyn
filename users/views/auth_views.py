from rest_framework_simplejwt.views import TokenObtainPairView

from users.serializers.user_serializers import CustomTokenObtainPairSerializer


class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
