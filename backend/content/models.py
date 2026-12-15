"""What Evangelia publishes: articles, guides and stories, tied together by topics.

Shaped like Ochorus's library: each piece is one row per language sharing a
slug, unique by (slug, language). There is no fallback to English: a language
shows only what has been written or translated into it.

Courses and presentations arrive in Phase 2. Books and sermons are not kept
here at all: they live on Ochorus, and a piece links to them by Ochorus slug
(`ochorus_links`).
"""

from django.conf import settings
from django.db import models


def language_choices():
    return [(code, code) for code in settings.CONTENT_LANGUAGES]


class Topic(models.Model):
    """A question or subject, e.g. "resurrection", "problem-of-evil"."""

    slug = models.SlugField(max_length=80, unique=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "slug"]

    def __str__(self):
        return self.slug


class TopicTranslation(models.Model):
    topic = models.ForeignKey(
        Topic, related_name="translations", on_delete=models.CASCADE
    )
    language = models.CharField(max_length=8, choices=language_choices)
    name = models.CharField(max_length=120)
    question = models.CharField(
        max_length=200, blank=True, help_text='e.g. "Did Jesus rise from the dead?"'
    )
    summary = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["topic", "language"], name="topic_translation_unique"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.language})"


class Entry(models.Model):
    """Fields every published piece shares."""

    class Status(models.TextChoices):
        DRAFT = "draft"
        PUBLISHED = "published"

    class Source(models.TextChoices):
        ORIGINAL = "original"
        AI_TRANSLATION = "ai_translation"

    slug = models.SlugField(max_length=120)
    language = models.CharField(max_length=8, choices=language_choices, default="en")
    title = models.CharField(max_length=200)
    summary = models.CharField(
        max_length=300,
        blank=True,
        help_text="One or two sentences; also the search snippet.",
    )
    body = models.TextField(
        help_text="Markdown. Scripture references like JHN.3.16 or JHN.3.16-18 become popovers."
    )
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.DRAFT
    )
    source_type = models.CharField(
        max_length=20, choices=Source.choices, default=Source.ORIGINAL
    )
    published_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    topics = models.ManyToManyField(Topic, blank=True, related_name="+")
    passages = models.JSONField(
        default=list, blank=True, help_text='Passages it draws on, e.g. ["1CO.15.3-8"].'
    )
    ochorus_links = models.JSONField(
        default=list, blank=True, help_text="Ochorus book or sermon slugs to recommend."
    )

    class Meta:
        abstract = True
        ordering = ["-published_at", "slug"]

    def __str__(self):
        return f"{self.title} ({self.language})"


class Article(Entry):
    """A focused answer to one question."""

    class Meta(Entry.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="article_slug_language"
            )
        ]


class Guide(Entry):
    """A practical how-to, printable."""

    class Meta(Entry.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="guide_slug_language"
            )
        ]


class Story(Entry):
    """A true account of evangelism, answered prayer, a miracle or a conversion."""

    class Theme(models.TextChoices):
        EVANGELISM = "evangelism"
        PRAYER = "prayer"
        MIRACLE = "miracle"
        CONVERSION = "conversion"

    theme = models.CharField(max_length=20, choices=Theme.choices)
    place = models.CharField(
        max_length=120, blank=True, help_text='e.g. "Wales" or "Seoul, Korea"'
    )
    year = models.CharField(
        max_length=20, blank=True, help_text='e.g. "1904" or "1980s"'
    )
    source = models.TextField(
        blank=True,
        help_text="Where the account comes from (book, testimony with permission, interview). Required to publish.",
    )
    source_url = models.URLField(blank=True)

    class Meta(Entry.Meta):
        verbose_name_plural = "stories"
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="story_slug_language"
            )
        ]
