
from django.core import serializers
from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """
    Allows access only to users with the ADMIN role.
    """

    message = "Only administrators can perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "ADMIN"
        )


class IsTechnicianOrAdmin(BasePermission):
    """
    Allows technicians and administrators.
    Used for pallet loading and unloading.
    """

    message = "Only technicians and administrators can perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ["TECHNICIAN", "ADMIN"]
        )


class IsAuditorOrAdmin(BasePermission):
    """
    Allows auditors and administrators.
    Used for inspection and dashboard access.
    """

    message = "Only auditors and administrators can access this resource."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ["AUDITOR", "ADMIN"]
        )