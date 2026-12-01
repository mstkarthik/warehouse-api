
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.shortcuts import get_object_or_404

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .serializers import CustomTokenObtainPairSerializer


from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404

from rest_framework import generics, serializers
from rest_framework.views import APIView

from .permissions import IsAdmin
from .serializers import (
    UserListSerializer,
    UserCreateSerializer,
    UserUpdateSerializer,
    PasswordResetSerializer,
)

User = get_user_model()


class LoginView(TokenObtainPairView):
    """
    Authenticates a user and returns access and refresh tokens.
    """

    serializer_class = CustomTokenObtainPairSerializer


class RefreshTokenView(TokenRefreshView):
    """
    Generates a new access token using a valid refresh token.
    """

    pass


class CurrentUserView(APIView):
    """
    Returns information about the currently authenticated user.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role,
            },
            status=status.HTTP_200_OK,
        )


class AdminUserListCreateView(generics.ListCreateAPIView):
    """
    Allows administrators to list and create users.
    """

    permission_classes = [IsAdmin]
    queryset = User.objects.all().order_by("id")

    def get_serializer_class(self):
        if self.request.method == "POST":
            return UserCreateSerializer
        return UserListSerializer


class AdminUserDetailView(generics.RetrieveUpdateAPIView):
    """
    Allows administrators to view and update user details.
    """

    permission_classes = [IsAdmin]
    queryset = User.objects.all()

    def get_serializer_class(self):
        if self.request.method == "GET":
            return UserListSerializer
        return UserUpdateSerializer

    def perform_update(self, serializer):
        target_user = self.get_object()
        changes = serializer.validated_data

        # Prevent an administrator from accidentally
        # removing their own administrative access.
        if target_user.id == self.request.user.id:
            if changes.get("is_active") is False:
                raise serializers.ValidationError(
                    "You cannot deactivate your own account."
                )

            if "role" in changes:
                raise serializers.ValidationError(
                    "You cannot change your own role."
                )

        serializer.save()



class AdminPasswordResetView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, user_id):
        user = get_object_or_404(User, pk=user_id)

        serializer = PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])

        return Response(
            {"message": "Password reset successfully."},
            status=status.HTTP_200_OK
        )
