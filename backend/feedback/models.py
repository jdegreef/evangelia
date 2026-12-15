"""What readers tell us about a page: a mistake, a weak answer, an idea.

From the "Something wrong on this page?" link at the foot of every page, as
Ochorus's feedback app. Apologetics answers need to be accurate, and readers
are the best proofreaders. Kept private for editors; never shown on the site.
"""

from django.db import models


class Feedback(models.Model):
    class Kind(models.TextChoices):
        MISTAKE = "mistake", "A mistake (fact, typo, broken link)"
        ANSWER = "answer", "The answer could be better"
        IDEA = "idea", "An idea or request"
        OTHER = "other", "Something else"

    class Status(models.TextChoices):
        NEW = "new", "New"
        DONE = "done", "Dealt with"
        DISMISSED = "dismissed", "Dismissed"

    path = models.CharField(max_length=300)
    language = models.CharField(max_length=8)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.MISTAKE)
    message = models.TextField(max_length=2000)
    # Only to reply; optional.
    email = models.EmailField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.NEW)
    note = models.TextField(blank=True, help_text="Editors' note, private.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "feedback"

    def __str__(self):
        return f"{self.get_kind_display()} on {self.path}"
