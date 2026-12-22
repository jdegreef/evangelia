"""What Evangelia publishes: articles, guides and stories, tied together by topics.

Shaped like Ochorus's library: each piece is one row per language sharing a
slug, unique by (slug, language). There is no fallback to English: a language
shows only what has been written or translated into it.

Stories are the Testimonies section (`Story` below, served as "testimonies"):
true accounts of conversions, miracles, answered prayer, ministry and
deliverance, each with its source and how far it has been verified. Readers
send their own through `TestimonySubmission`, which editors interview and turn
into a draft `Story`; nothing a reader sends is ever published as is.

Courses and presentations arrive in Phase 2. Books and sermons are not kept
here at all: they live on Ochorus, and a piece links to them by Ochorus slug
(`ochorus_links`).
"""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from scripture.bible import BadReference, parse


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


class Reviewed(models.Model):
    """Who checked a piece, shown to readers ("Reviewed by …") and to search
    engines (reviewedBy). Left blank until a named person has reviewed it:
    the site never claims a review that did not happen."""

    reviewed_by = models.CharField(
        max_length=120,
        blank=True,
        help_text="The person who checked this page, as readers should see it, "
        'e.g. "Rev. Ana Ruiz, pastor, Iglesia Vida". Leave blank until reviewed.',
    )
    reviewed_at = models.DateField(null=True, blank=True)

    class Meta:
        abstract = True


class Article(Reviewed, Entry):
    """A focused answer to one question."""

    class Meta(Entry.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="article_slug_language"
            )
        ]


class Guide(Reviewed, Entry):
    """A practical how-to, printable."""

    class Meta(Entry.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="guide_slug_language"
            )
        ]


class Story(Entry):
    """A true testimony. Must say where it comes from (`source`) to be published.

    The story can be told in the three-part shape (`before`, `turning_point`,
    `after`), in `body`, or both: `body` then follows the three parts.
    """

    class Category(models.TextChoices):
        CONVERSION = "conversion", "Conversions"
        MIRACLE = "miracle", "Miracles & healing"
        PRAYER = "prayer", "Answered prayer"
        MINISTRY = "ministry", "Ministry & mission"
        DELIVERANCE = "deliverance", "Deliverance & restoration"

    class Background(models.TextChoices):
        ATHEIST = "atheist", "Atheist or agnostic"
        MUSLIM = "muslim", "Muslim"
        HINDU = "hindu", "Hindu"
        BUDDHIST = "buddhist", "Buddhist"
        JEWISH = "jewish", "Jewish"
        NEW_AGE = "new_age", "New Age or occult"
        NOMINAL = "nominal", "Nominal or lapsed Christian"
        ADDICTION = "addiction", "Addiction"
        PRISON = "prison", "Prison or crime"
        OTHER_FAITH = "other_faith", "Another religion"

    class Verification(models.TextChoices):
        SELF_REPORTED = "self_reported", "Self-reported"
        CHURCH = "church", "Confirmed by a church or ministry"
        DOCUMENTED = "documented", "Records seen (e.g. medical)"
        PUBLISHED = "published", "Published or historical record"

    body = models.TextField(
        blank=True,
        help_text="Markdown. Optional if the three parts below tell the story; "
        "otherwise the whole story, or a transcript of the video.",
    )
    category = models.CharField(max_length=20, choices=Category.choices)
    background = models.CharField(
        max_length=20,
        choices=Background.choices,
        blank=True,
        help_text="Where the person came from, for conversions and deliverance.",
    )
    person_name = models.CharField(
        max_length=120,
        blank=True,
        help_text='How the person is named, e.g. "Maria" or "Pastor Juan Pérez".',
    )
    protect_identity = models.BooleanField(
        default=False,
        help_text="For people at risk (e.g. converts where conversion is dangerous): "
        "first name or a changed name only, no photo, region not town. The page says so.",
    )
    country = models.CharField(
        max_length=2,
        blank=True,
        help_text='ISO country code, e.g. "CR", "ES", "IN". Leave blank if it must stay hidden.',
    )
    place = models.CharField(
        max_length=120, blank=True, help_text='e.g. "Wales" or "Seoul, Korea"'
    )
    year = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="When it happened (about), e.g. 1904."
    )
    before = models.TextField(blank=True, help_text="Markdown. Life before.")
    turning_point = models.TextField(blank=True, help_text="Markdown. What happened.")
    after = models.TextField(blank=True, help_text="Markdown. Life since.")
    key_verse = models.CharField(
        max_length=40,
        blank=True,
        help_text='The verse the story points to, e.g. "2CO.5.17".',
    )
    video_url = models.URLField(
        blank=True,
        help_text="YouTube or Vimeo link; the body then holds the transcript.",
    )
    audio_url = models.URLField(blank=True)
    image_url = models.URLField(
        blank=True,
        help_text="Photo, also the share image. Never with protected identity.",
    )
    verification = models.CharField(
        max_length=20,
        choices=Verification.choices,
        default=Verification.SELF_REPORTED,
    )
    verification_note = models.CharField(
        max_length=300,
        blank=True,
        help_text='Shown to readers, e.g. "Confirmed by the pastor of Iglesia Vida, San José".',
    )
    source = models.TextField(
        blank=True,
        help_text="Where the account comes from (book, testimony with permission, interview). Required to publish.",
    )
    source_url = models.URLField(blank=True)
    featured_from = models.DateField(
        null=True,
        blank=True,
        help_text="Feature it from this date (the newest date not in the future is the featured story).",
    )
    # Editorial record; never shown to readers.
    reviewed_by = models.CharField(max_length=120, blank=True)
    reviewed_at = models.DateField(null=True, blank=True)
    consent_on_file = models.BooleanField(
        default=False,
        help_text="The person (or the publisher) agreed to this being published. Required to publish, "
        "except for published or historical records.",
    )
    follow_up_on = models.DateField(
        null=True, blank=True, help_text="When to check in with the person again."
    )
    editor_notes = models.TextField(blank=True)
    # Reader responses, counted per row.
    prayed_count = models.PositiveIntegerField(default=0)
    encouraged_count = models.PositiveIntegerField(default=0)

    class Meta(Entry.Meta):
        verbose_name = "testimony"
        verbose_name_plural = "testimonies"
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="story_slug_language"
            )
        ]

    # Paths the site uses under /testimonies/, so no testimony may take them.
    RESERVED_SLUGS = {"share", "category", "collections", "featured", "submit"}

    def clean(self):
        errors = {}
        if self.slug in self.RESERVED_SLUGS:
            errors["slug"] = "This slug is reserved by the site."
        if self.key_verse:
            try:
                parse(self.key_verse)
            except BadReference:
                errors["key_verse"] = 'Write it like "JHN.3.16" or "JHN.3.16-18".'
        if self.protect_identity and self.image_url:
            errors["image_url"] = "No photo when the identity is protected."
        if self.status == Entry.Status.PUBLISHED:
            if not self.source.strip():
                errors["source"] = "A testimony must say where it comes from."
            if not (self.body.strip() or self.turning_point.strip()):
                errors["body"] = "Tell the story in the body or the three parts."
            if (
                not self.consent_on_file
                and self.verification != self.Verification.PUBLISHED
            ):
                errors["consent_on_file"] = "Record consent before publishing."
        if errors:
            raise ValidationError(errors)


class TestimonyCollection(models.Model):
    """A curated set of testimonies, e.g. "From Islam to Christ", or a page made
    to send to a friend ("Read this if you doubt God exists")."""

    slug = models.SlugField(max_length=80, unique=True)
    order = models.PositiveIntegerField(default=0)
    story_slugs = models.JSONField(
        default=list,
        blank=True,
        help_text='Testimony slugs, in order, e.g. ["from-darkness-to-light"]. '
        "Each language shows those published in it.",
    )

    class Meta:
        ordering = ["order", "slug"]

    def __str__(self):
        return self.slug


class TestimonyCollectionTranslation(models.Model):
    collection = models.ForeignKey(
        TestimonyCollection, related_name="translations", on_delete=models.CASCADE
    )
    language = models.CharField(max_length=8, choices=language_choices)
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["collection", "language"], name="collection_translation_unique"
            )
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"


class TestimonySubmission(models.Model):
    """A reader's own story, sent from "Share your story". Private: an editor
    reads it, follows up, and may turn it into a draft testimony."""

    class Status(models.TextChoices):
        NEW = "new"
        CONTACTED = "contacted"
        INTERVIEWED = "interviewed"
        DRAFTED = "drafted", "Drafted as a testimony"
        DECLINED = "declined"

    name = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    country = models.CharField(max_length=80, blank=True)
    language = models.CharField(max_length=8, choices=language_choices, default="en")
    category = models.CharField(
        max_length=20, choices=Story.Category.choices, blank=True
    )
    title = models.CharField(max_length=200, blank=True)
    # The story, told in the three-part shape the form asks for, or all at once
    # in `story` (older submissions, and readers who prefer to write freely).
    before = models.TextField(blank=True, help_text="Life before.")
    turning_point = models.TextField(blank=True, help_text="What happened.")
    after = models.TextField(blank=True, help_text="Life since.")
    story = models.TextField(blank=True)
    key_verse = models.CharField(
        max_length=80, blank=True, help_text="The verse they chose, as they wrote it."
    )
    prefers_call = models.BooleanField(
        default=False,
        help_text="Would rather tell the story in a call than in writing.",
    )
    media_url = models.URLField(
        blank=True, help_text="A video or audio link the reader sent."
    )
    church = models.CharField(
        max_length=200, blank=True, help_text="A church or pastor who knows the story."
    )
    consent_publish = models.BooleanField()
    consent_contact = models.BooleanField(default=False)
    anonymous = models.BooleanField(
        default=False, help_text="Publish without the name."
    )
    at_risk = models.BooleanField(
        default=False, help_text="Sharing this could put the person in danger."
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.NEW)
    editor_notes = models.TextField(blank=True)
    testimony = models.ForeignKey(
        Story, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        text = self.title or self.turning_point or self.story or self.before
        return f"{text[:40]} ({self.name})"
