"""Unclassified routes and historical products default to no access."""
from rest_framework.permissions import BasePermission


class DenyUnclassified(BasePermission):
    def has_permission(self, request, view):
        return False


class AssignedMetadata(BasePermission):
    def has_permission(self, request, view):
        return (request.user.is_authenticated and request.user.is_active
                and view.action in {"list", "retrieve"} and request.method in {"GET", "HEAD"}
                and view.get_queryset().exists())

    def has_object_permission(self, request, view, obj):
        return view.get_queryset().filter(pk=obj.pk).exists()
