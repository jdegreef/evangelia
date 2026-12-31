"""People who want to follow Jesus, or to talk about it, and wrote to us.

From the "Write to us" form at the end of /follow/ (docs/connect.md). What
someone writes here says what they believe, so it is private: only editors
see it, it is never published, and it is deleted once it has done its work.
"""

from django.db import models


class ContactRequest(models.Model):
    class About(models.TextChoices):
        DECIDED = "decided", "Has decided to follow Jesus"
        QUESTIONS = "questions", "Interested, with questions"
        CHURCH = "church", "Wants help finding a church"
        OTHER = "other", "Something else"

    class Status(models.TextChoices):
        NEW = "new", "Waiting for a reply"
        TALKING = "talking", "In conversation"
        DONE = "done", "Finished"
        DISMISSED = "dismissed", "Spam or not for us"

    about = models.CharField(max_length=10, choices=About.choices)
    name = models.CharField(max_length=120)
    email = models.EmailField()
    place = models.CharField(max_length=200, blank=True)
    message = models.TextField(max_length=4000, blank=True)
    language = models.CharField(max_length=8)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.NEW)
    replied_by = models.CharField(
        max_length=120, blank=True, help_text="Who is writing back."
    )
    note = models.TextField(blank=True, help_text="Private.")
    # When the people who reply were emailed; empty if that failed.
    notified_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        # No name or address: this can reach a log.
        return f"Contact request {self.pk}"
