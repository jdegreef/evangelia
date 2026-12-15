"""The apologetics library: questions, studies and the glossary.

Like the `content` app, each piece is one row per language sharing a slug,
unique by (slug, language), with no fallback to English.

- A **Question** is a common objection with a short answer (a minute's read)
  and a longer essay.
- A **Study** is a longer page in one of three sections: the "Why I believe"
  path (read in order), the comparison guides (Christianity beside another
  worldview) and the evidence pages (manuscripts, archaeology and so on).
- A **Term** is a glossary entry.

The first set is written as Markdown files under `apologetics/library/` and
loaded by `manage.py load_apologetics` on each deploy. A row an editor has
changed in the admin is left alone by the loader (see `loaded_hash`).

In Markdown, a Scripture link is written `[John 3:16](owb:JHN.3.16)`; the site
turns it into a link to that passage on Open Word Bible.
"""

import hashlib
import json

from django.conf import settings
from django.db import models


def language_choices():
    return [(code, code) for code in settings.CONTENT_LANGUAGES]


class Status(models.TextChoices):
    DRAFT = "draft"
    PUBLISHED = "published"


class Piece(models.Model):
    slug = models.SlugField(max_length=120)
    language = models.CharField(max_length=8, choices=language_choices, default="en")
    title = models.CharField(max_length=200)
    summary = models.CharField(
        max_length=300,
        blank=True,
        help_text="One or two sentences; also the search snippet.",
    )
    body = models.TextField(
        blank=True,
        help_text="Markdown. Link Scripture as [John 3:16](owb:JHN.3.16).",
    )
    order = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.DRAFT
    )
    passages = models.JSONField(
        default=list,
        blank=True,
        help_text='Key passages shown in full, e.g. ["1CO.15.3-8"].',
    )
    related = models.JSONField(
        default=list, blank=True, help_text="Slugs of related questions."
    )
    updated_at = models.DateTimeField(auto_now=True)
    loaded_hash = models.CharField(
        max_length=64,
        blank=True,
        editable=False,
        help_text="Hash of the fields as last loaded from apologetics/library/.",
    )

    # Fields the loader writes and hashes; subclasses add theirs.
    LOADED_FIELDS = [
        "title",
        "summary",
        "body",
        "order",
        "status",
        "passages",
        "related",
    ]

    class Meta:
        abstract = True
        ordering = ["order", "slug"]

    def __str__(self):
        return f"{self.title} ({self.language})"

    def fields_hash(self) -> str:
        values = {name: getattr(self, name) for name in self.LOADED_FIELDS}
        blob = json.dumps(values, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(blob.encode()).hexdigest()


class Question(Piece):
    """A common objection, with a short answer and a longer essay (`body`)."""

    class Category(models.TextChoices):
        GOD = "god"
        JESUS = "jesus"
        BIBLE = "bible"
        SUFFERING = "suffering"
        SCIENCE = "science"
        RELIGIONS = "religions"
        LIFE = "life"

    category = models.CharField(max_length=20, choices=Category.choices)
    short_answer = models.TextField(
        help_text="Markdown, about 150 words: the answer in a minute."
    )
    video_url = models.URLField(
        blank=True,
        help_text="Optional short video (YouTube or Vimeo link), shown above the "
        "short answer. Set here in the admin; the library files never change it.",
    )

    LOADED_FIELDS = [*Piece.LOADED_FIELDS, "category", "short_answer"]

    class Meta(Piece.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="question_slug_language"
            )
        ]


class Study(Piece):
    """A longer page: a step of the path, a comparison guide or an evidence page."""

    class Section(models.TextChoices):
        PATH = "path", "Why I believe"
        COMPARE = "compare", "Comparison guide"
        EVIDENCE = "evidence", "Evidence"

    section = models.CharField(max_length=20, choices=Section.choices)

    LOADED_FIELDS = [*Piece.LOADED_FIELDS, "section"]

    class Meta(Piece.Meta):
        verbose_name_plural = "studies"
        ordering = ["section", "order", "slug"]
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="study_slug_language"
            )
        ]


class Term(Piece):
    """A glossary entry: `title` is the term, `body` its definition."""

    class Meta(Piece.Meta):
        ordering = ["title"]
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="term_slug_language"
            )
        ]
