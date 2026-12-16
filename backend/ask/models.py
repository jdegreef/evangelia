"""Questions readers put to Ask Evangelia, with the answers they were given.

Kept for three things: answering the same question again without paying for
it (see assistant.answer), the spending limits (settings.ASK_*), and showing
editors what people really ask. No name, address or account is stored.
"""

from django.db import models


class AskedQuestion(models.Model):
    question = models.TextField(max_length=500)
    # The question folded for matching repeats: lowercase, single spaces.
    normalized = models.CharField(max_length=500, db_index=True)
    language = models.CharField(max_length=8)
    answer = models.TextField(blank=True)
    # [{n, kind, title, path}] for content, [{n, kind: "scripture", title, ref}].
    sources = models.JSONField(default=list, blank=True)
    # "answered", "no_sources" (nothing on the site fits), "declined" (refused),
    # "error" (the API failed), "repeat" (served from an earlier answer).
    outcome = models.CharField(max_length=12, default="answered")
    model = models.CharField(max_length=40, blank=True)
    input_tokens = models.PositiveIntegerField(default=0)
    output_tokens = models.PositiveIntegerField(default=0)
    cost_usd = models.DecimalField(max_digits=8, decimal_places=5, default=0)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "asked question"

    def __str__(self):
        return self.question[:80]
