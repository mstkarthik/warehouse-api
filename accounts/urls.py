
from django.urls import path

from .views import (
    LoginView,
    RefreshTokenView,
    CurrentUserView,
    AdminUserListCreateView,
    AdminUserDetailView,
    AdminPasswordResetView,
)

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("token/refresh/", RefreshTokenView.as_view(), name="token-refresh"),
    path("me/", CurrentUserView.as_view(), name="current-user"),
      path("users/", AdminUserListCreateView.as_view(), name="admin-users"),
    path("users/<int:pk>/", AdminUserDetailView.as_view(), name="admin-user-detail"),
    path(
        "users/<int:user_id>/reset-password/",
        AdminPasswordResetView.as_view(),
        name="admin-reset-password",
    ),
]
