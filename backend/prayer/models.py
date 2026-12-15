"""The prayer wall: readers ask for prayer, others pray, and answers are told.

Every request is read by an editor before it appears (moderated), and it
never shows a surname, an email or anything else that names the person
beyond the first name they chose to give. When a prayer is answered, an
editor marks it so, with the reader's own short note; an answer is where
a testimony may begin (docs/testimonies.md).
"""

from django.db import models


class PrayerRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Waiting for review"
        APPROVED = "approved", "On the wall"
        ANSWERED = "answered", "Answered"
        HIDDEN = "hidden", "Not shown"

    language = models.CharField(max_length=8)
    first_name = models.CharField(max_length=40, blank=True)
    text = models.TextField(max_length=600)
    # Only so an editor can ask whether a prayer was answered; never shown.
    email = models.EmailField(blank=True)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    answer = models.TextField(
        blank=True, max_length=600, help_text="How it was answered, shown publicly."
    )
    prayed = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-approved_at", "-created_at"]

    def __str__(self):
        return f"{self.first_name or 'Someone'}: {self.text[:50]}"
