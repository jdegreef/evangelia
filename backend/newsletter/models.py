"""The weekly email: one question, one story and one verse, in each language.

People sign up on the site and confirm by a link in their email (double
opt-in), so nobody receives it who did not ask. Every email carries a one-click
unsubscribe link. An editor prepares each week's Digest in the admin (the
`plan_digests` command drafts them) and marks it ready; `send_digests` sends
the ready ones that are due.
"""

import secrets

from django.conf import settings
from django.db import models

from content.models import Story, Topic


def language_choices():
    return [(code, code) for code in settings.CONTENT_LANGUAGES]


def new_token():
    return secrets.token_urlsafe(32)


class Subscriber(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending"
        CONFIRMED = "confirmed"
        UNSUBSCRIBED = "unsubscribed"

    email = models.EmailField(unique=True)
    language = models.CharField(max_length=8, choices=language_choices, default="en")
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    # In the confirm and unsubscribe links; never shown anywhere else.
    token = models.CharField(max_length=64, unique=True, default=new_token)
    created_at = models.DateTimeField(auto_now_add=True)
    confirm_sent_at = models.DateTimeField(null=True, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    unsubscribed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.email} ({self.language}, {self.status})"


class Digest(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft"
        READY = "ready"
        SENT = "sent"

    language = models.CharField(max_length=8, choices=language_choices, default="en")
    send_on = models.DateField(help_text="The day it goes out.")
    subject = models.CharField(max_length=150, blank=True)
    intro = models.TextField(blank=True, help_text="A short opening line or two.")
    question = models.ForeignKey(
        Topic,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="A question with a page in this language.",
    )
    story = models.ForeignKey(
        Story,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="A published testimony in this language.",
    )
    verse = models.CharField(
        max_length=40, blank=True, help_text="e.g. JHN.3.16 or ROM.5.6-8"
    )
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.DRAFT
    )
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-send_on", "language"]
        constraints = [
            models.UniqueConstraint(
                fields=["send_on", "language"], name="digest_week_language"
            )
        ]

    def __str__(self):
        return f"{self.send_on} ({self.language})"


class Delivery(models.Model):
    """One digest sent to one subscriber, so a re-run never sends it twice."""

    digest = models.ForeignKey(
        Digest, on_delete=models.CASCADE, related_name="deliveries"
    )
    subscriber = models.ForeignKey(
        Subscriber, on_delete=models.CASCADE, related_name="+"
    )
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "deliveries"
        constraints = [
            models.UniqueConstraint(
                fields=["digest", "subscriber"], name="delivery_once"
            )
        ]
