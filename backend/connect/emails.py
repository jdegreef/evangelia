"""Telling the people who reply that someone has written."""

import logging

from django.conf import settings
from django.core.mail import EmailMessage
from django.utils import timezone

from .models import ContactRequest

log = logging.getLogger(__name__)


def is_open(language: str) -> bool:
    """Whether someone is in place to write back in this language."""
    return settings.CONNECT_OPEN and language in settings.CONNECT_LANGUAGES


def notify(contact: ContactRequest) -> bool:
    """Email CONNECT_EMAILS about one request; a plain Reply goes to its writer.

    A failure is recorded (notified_at stays empty, and the admin shows it),
    never raised: the request is already saved.
    """
    lines = [
        f"{contact.name} wrote to Evangelia.",
        "Press Reply to answer: your reply goes straight to them.",
        "",
        f"About: {contact.get_about_display()}",
        f"Language: {contact.language}",
        f"Place: {contact.place or '(not given)'}",
        f"Email: {contact.email}",
        "",
        contact.message or "(no message)",
        "",
        "When you have replied, mark it here:",
        f"{settings.API_URL}/admin/connect/contactrequest/{contact.pk}/change/",
    ]
    try:
        EmailMessage(
            subject=f"Someone wrote to Evangelia: {contact.get_about_display()}",
            body="\n".join(lines),
            to=settings.CONNECT_EMAILS,
            reply_to=[contact.email],
        ).send()
    except Exception as error:
        # The type only: a traceback would carry what the person wrote.
        log.error("Could not notify about %s: %s", contact, type(error).__name__)
        return False
    contact.notified_at = timezone.now()
    contact.save(update_fields=["notified_at"])
    return True
