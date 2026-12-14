from django.conf import settings
from rest_framework.permissions import BasePermission


def is_editor(user) -> bool:
    return bool(
        user and user.is_authenticated and user.email.lower() in settings.ADMIN_EMAILS
    )


class IsEditor(BasePermission):
    """Content editors: the Open Word Bible accounts listed in ADMIN_EMAILS."""

    def has_permission(self, request, view):
        return is_editor(request.user)
