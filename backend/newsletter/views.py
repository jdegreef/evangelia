from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.utils import timezone
from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from .emails import send_confirmation
from .models import Subscriber

RESEND_AFTER = timedelta(minutes=10)


class SignupThrottle(AnonRateThrottle):
    scope = "newsletter"


@api_view(["POST"])
@throttle_classes([SignupThrottle])
def subscribe(request):
    """POST {email, language}: send a confirmation link.

    The answer is the same whether or not the address is already on the list,
    so the form never tells anyone who subscribes.
    """
    if not settings.NEWSLETTER_OPEN:
        return Response({"code": "closed"}, status=503)
    email = str(request.data.get("email", "")).strip().lower()
    language = request.data.get("language", "en")
    try:
        validate_email(email)
    except ValidationError:
        return Response({"code": "bad_email"}, status=400)
    if language not in settings.CONTENT_LANGUAGES:
        language = "en"

    subscriber, _ = Subscriber.objects.get_or_create(
        email=email, defaults={"language": language}
    )
    if subscriber.status != Subscriber.Status.CONFIRMED:
        recently = subscriber.confirm_sent_at and (
            timezone.now() - subscriber.confirm_sent_at < RESEND_AFTER
        )
        if subscriber.status == Subscriber.Status.UNSUBSCRIBED:
            subscriber.status = Subscriber.Status.PENDING
        subscriber.language = language
        subscriber.save(update_fields=["status", "language"])
        if not recently:
            send_confirmation(subscriber)
    return Response({"code": "check_email"}, status=202)


def _token(request) -> str:
    return str(request.query_params.get("token") or request.data.get("token") or "")


@api_view(["POST"])
def confirm(request):
    """POST {token}: the link in the confirmation email, opened on the site."""
    subscriber = Subscriber.objects.filter(token=_token(request)).first()
    if subscriber is None:
        return Response({"code": "bad_token"}, status=404)
    if subscriber.status != Subscriber.Status.CONFIRMED:
        subscriber.status = Subscriber.Status.CONFIRMED
        subscriber.confirmed_at = timezone.now()
        subscriber.save(update_fields=["status", "confirmed_at"])
    return Response({"code": "confirmed", "language": subscriber.language})


@api_view(["POST"])
def unsubscribe(request):
    """POST {token} or ?token=: from the site's unsubscribe page, or a mail app's
    one-click unsubscribe (RFC 8058), which POSTs to the List-Unsubscribe URL."""
    subscriber = Subscriber.objects.filter(token=_token(request)).first()
    if subscriber is None:
        return Response({"code": "bad_token"}, status=404)
    if subscriber.status != Subscriber.Status.UNSUBSCRIBED:
        subscriber.status = Subscriber.Status.UNSUBSCRIBED
        subscriber.unsubscribed_at = timezone.now()
        subscriber.save(update_fields=["status", "unsubscribed_at"])
    return Response({"code": "unsubscribed"})
