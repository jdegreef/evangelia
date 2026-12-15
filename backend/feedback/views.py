from django.conf import settings
from rest_framework import serializers, status
from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from .models import Feedback


class FeedbackSerializer(serializers.ModelSerializer):
    # A field people never see; bots fill it in.
    website = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = Feedback
        fields = ("path", "language", "kind", "message", "email", "website")

    def validate_path(self, value):
        if not value.startswith("/") or value.startswith("//"):
            raise serializers.ValidationError("A path on this site.")
        return value

    def validate_language(self, value):
        if value not in settings.CONTENT_LANGUAGES:
            raise serializers.ValidationError("Unknown language.")
        return value

    def validate_message(self, value):
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError("Too short.")
        return value

    def create(self, data):
        data.pop("website", None)
        return super().create(data)


@api_view(["POST"])
@throttle_classes([ScopedRateThrottle])
def send_feedback(request):
    """POST /api/feedback/ {path, language, kind, message, email?}: kept for editors."""
    serializer = FeedbackSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    if serializer.validated_data.get("website"):
        return Response({"ok": True}, status=status.HTTP_201_CREATED)
    serializer.save()
    return Response({"ok": True}, status=status.HTTP_201_CREATED)


send_feedback.cls.throttle_scope = "feedback"
