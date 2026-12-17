"""Resources for sharing the faith: gospel presentations, conversation guides,
the next steps for a new believer, and "Bible verses about…" pages (verses for
a need such as anxiety or grief, grouped under short headings, served at
/verses/<slug>/).

Each resource is a run of short sections, every one tied to the Scripture it
rests on, so that the same row can be read on the site, printed as a folded
tract and sent as a WhatsApp card. Like the content app, a resource is one row
per language sharing a slug, unique by (slug, language), with no English
fallback.

The first resources are written as Markdown under `share/seed/<language>/` and
loaded by `manage.py load_share_seed` (run on every deploy, creating only what
is missing, so that an editor's changes in the admin are never overwritten).
"""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from scripture import bible


def language_choices():
    return [(code, code) for code in settings.CONTENT_LANGUAGES]


def validate_refs(value):
    if not isinstance(value, list):
        raise ValidationError('Give a list of references, e.g. ["ROM.3.23"].')
    for ref in value:
        validate_ref(ref)


def validate_ref(ref):
    if not ref:
        return
    try:
        bible.parse(ref)
    except bible.BadReference as err:
        raise ValidationError(
            f"{ref} is not a reference like JHN.3.16 or JHN.3.16-18."
        ) from err


class Resource(models.Model):
    class Kind(models.TextChoices):
        PRESENTATION = "presentation", "Gospel presentation"
        CONVERSATION = "conversation", "Conversation guide"
        NEXT_STEPS = "next_steps", "Next steps for new believers"
        VERSES = "verses", "Bible verses about a need"

    class Status(models.TextChoices):
        DRAFT = "draft"
        PUBLISHED = "published"

    slug = models.SlugField(max_length=120)
    language = models.CharField(max_length=8, choices=language_choices, default="en")
    kind = models.CharField(max_length=20, choices=Kind.choices)
    title = models.CharField(max_length=200)
    summary = models.CharField(
        max_length=300,
        blank=True,
        help_text="One or two sentences; also the search snippet.",
    )
    intro = models.TextField(blank=True, help_text="Markdown, before the sections.")
    closing = models.TextField(
        blank=True,
        help_text="Markdown, after the sections: how to respond, a prayer, what next.",
    )
    share_text = models.CharField(
        max_length=280,
        blank=True,
        help_text="The short message sent with a WhatsApp share; the page's link is added after it.",
    )
    card_ref = models.CharField(
        max_length=40,
        blank=True,
        validators=[validate_ref],
        help_text="The verse printed on the share card, e.g. JHN.3.16.",
    )
    order = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.DRAFT
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["kind", "order", "slug"]
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="share_resource_slug_language"
            )
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"


class Section(models.Model):
    resource = models.ForeignKey(
        Resource, related_name="sections", on_delete=models.CASCADE
    )
    order = models.PositiveIntegerField(default=0)
    heading = models.CharField(max_length=200)
    body = models.TextField(help_text="Markdown.")
    refs = models.JSONField(
        default=list,
        blank=True,
        validators=[validate_refs],
        help_text='Passages printed with this section, e.g. ["ROM.3.23", "ROM.6.23"].',
    )

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.heading
