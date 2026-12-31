from django.conf import settings
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .emails import is_open, notify
from .models import ContactRequest


class ContactSerializer(serializers.ModelSerializer):
    # Consent to keep what they wrote; the form does not send without it.
    consent = serializers.BooleanField(write_only=True)

    class Meta:
        model = ContactRequest
        fields = ("about", "name", "email", "place", "message", "language", "consent")

    def validate_consent(self, value):
        if not value:
            raise serializers.ValidationError("Needed to write back.")
        return value

    def create(self, data):
        data.pop("consent")
        return super().create(data)


class ConnectView(APIView):
    """GET {languages}: where the form is open. POST: write to a real person."""

    throttle_scope = "connect"

    def get_throttles(self):
        return [ScopedRateThrottle()] if self.request.method == "POST" else []

    def get(self, request):
        return Response(
            {"languages": [c for c in settings.CONTENT_LANGUAGES if is_open(c)]}
        )

    def post(self, request):
        if not is_open(str(request.data.get("language", ""))):
            return Response({"code": "closed"}, status=503)
        # A field people never see; bots fill it in.
        if request.data.get("website"):
            return Response({"ok": True}, status=status.HTTP_201_CREATED)
        serializer = ContactSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        notify(serializer.save())
        return Response({"ok": True}, status=status.HTTP_201_CREATED)


connect = ConnectView.as_view()
