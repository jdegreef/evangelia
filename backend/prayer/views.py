from django.conf import settings
from django.db.models import F
from django.http import Http404
from django.shortcuts import get_object_or_404
from rest_framework import serializers, status
from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from .models import PrayerRequest

SHOWN = (PrayerRequest.Status.APPROVED, PrayerRequest.Status.ANSWERED)


def _language(request):
    language = request.query_params.get("language", "en")
    if language not in settings.CONTENT_LANGUAGES:
        raise Http404("No such language")
    return language


class RequestSerializer(serializers.ModelSerializer):
    website = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = PrayerRequest
        fields = ("language", "first_name", "text", "email", "website")

    def validate_language(self, value):
        if value not in settings.CONTENT_LANGUAGES:
            raise serializers.ValidationError("Unknown language.")
        return value

    def validate_text(self, value):
        value = value.strip()
        if len(value) < 5:
            raise serializers.ValidationError("Too short.")
        return value

    def create(self, data):
        data.pop("website", None)
        data["first_name"] = data.get("first_name", "").strip().split(" ")[0]
        return super().create(data)


def _json(row):
    return {
        "id": row.id,
        "first_name": row.first_name,
        "text": row.text,
        "answered": row.status == PrayerRequest.Status.ANSWERED,
        "answer": row.answer if row.status == PrayerRequest.Status.ANSWERED else "",
        "prayed": row.prayed,
        "date": (row.approved_at or row.created_at).date().isoformat(),
    }


@api_view(["GET", "POST"])
@throttle_classes([ScopedRateThrottle])
def wall(request):
    """GET: the wall in a language (newest 60). POST: a request, kept for review."""
    if request.method == "GET":
        rows = PrayerRequest.objects.filter(
            language=_language(request), status__in=SHOWN
        )[:60]
        response = Response({"results": [_json(r) for r in rows]})
        response["Cache-Control"] = "public, max-age=60"
        return response
    serializer = RequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    if not serializer.validated_data.get("website"):
        serializer.save()
    return Response({"ok": True}, status=status.HTTP_201_CREATED)


wall.cls.throttle_scope = "prayer_requests"


@api_view(["POST"])
@throttle_classes([ScopedRateThrottle])
def prayed(request, pk):
    """Someone prayed: count it. The site lets each browser count once."""
    row = get_object_or_404(PrayerRequest, pk=pk, status__in=SHOWN)
    PrayerRequest.objects.filter(pk=row.pk).update(prayed=F("prayed") + 1)
    row.refresh_from_db(fields=["prayed"])
    return Response({"prayed": row.prayed})


prayed.cls.throttle_scope = "prayed"
