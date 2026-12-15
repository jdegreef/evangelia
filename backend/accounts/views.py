from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .permissions import is_editor


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    user = request.user
    return Response(
        {
            "email": user.email,
            "display_name": user.first_name,
            "is_editor": is_editor(user),
            # May open the Django admin (editorial/views.py).
            "is_staff": user.is_staff or is_editor(user),
        }
    )
