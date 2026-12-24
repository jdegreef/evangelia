"""Courses, presentations and reading plans.

Like articles and guides, each course, presentation and reading plan is one row
per language sharing a slug, unique by (slug, language), with no fallback to
English. A course's lessons and quiz questions, and a plan's days, belong to
that language's row; the admin's "Start a translation" action copies them.

Readers' progress (lessons finished, plan days read, certificates) points at
the local user that Open Word Bible sign-in makes (accounts/authentication.py).
"""

import secrets

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from content.models import Entry


class Course(Entry):
    """A course: `body` is its introduction, shown above the lessons."""

    class Level(models.TextChoices):
        BEGINNER = "beginner"
        INTERMEDIATE = "intermediate"
        ADVANCED = "advanced"

    level = models.CharField(
        max_length=16, choices=Level.choices, default=Level.BEGINNER
    )
    order = models.PositiveIntegerField(
        default=0, help_text="Lower comes first on the courses page."
    )
    pass_mark = models.PositiveSmallIntegerField(
        default=70, help_text="Percent of a lesson's quiz to answer correctly."
    )

    class Meta(Entry.Meta):
        ordering = ["order", "-published_at", "slug"]
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="course_slug_language"
            )
        ]


class Lesson(models.Model):
    course = models.ForeignKey(Course, related_name="lessons", on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)
    slug = models.SlugField(max_length=120)
    title = models.CharField(max_length=200)
    summary = models.CharField(max_length=300, blank=True)
    body = models.TextField(help_text="Markdown.")
    video_url = models.URLField(
        blank=True, help_text="Optional YouTube or Vimeo link, shown above the lesson."
    )
    minutes = models.PositiveSmallIntegerField(
        default=10, help_text="About how long the lesson takes."
    )
    passages = models.JSONField(
        default=list, blank=True, help_text='Passages to read, e.g. ["MAT.28.18-20"].'
    )
    discussion = models.JSONField(
        default=list,
        blank=True,
        help_text="Open questions to think or talk about, shown under the lesson"
        ' and in the leader\'s guide, e.g. ["What stood out to you?"].',
    )

    class Meta:
        ordering = ["order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["course", "slug"], name="lesson_course_slug"
            )
        ]

    def __str__(self):
        return f"{self.order}. {self.title}"


class QuizQuestion(models.Model):
    lesson = models.ForeignKey(
        Lesson, related_name="questions", on_delete=models.CASCADE
    )
    order = models.PositiveIntegerField(default=0)
    prompt = models.CharField(max_length=300)
    choices = models.JSONField(
        default=list, help_text='The answers to choose from, e.g. ["A", "B", "C"].'
    )
    answer = models.PositiveSmallIntegerField(
        help_text="Which choice is right, counting from 0."
    )
    explanation = models.TextField(
        blank=True, help_text="Shown after answering: why the answer is right."
    )

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.prompt

    def clean(self):
        if not isinstance(self.choices, list) or len(self.choices) < 2:
            raise ValidationError({"choices": "Give at least two choices."})
        if self.answer is not None and self.answer >= len(self.choices):
            raise ValidationError(
                {"answer": "Counting from 0, pick one of the choices."}
            )


class LessonCompletion(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="+", on_delete=models.CASCADE
    )
    lesson = models.ForeignKey(
        Lesson, related_name="completions", on_delete=models.CASCADE
    )
    score = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="Quiz score in percent, if it had a quiz."
    )
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "lesson"], name="lesson_completion_unique"
            )
        ]


def new_certificate_code() -> str:
    return secrets.token_hex(5).upper()


class Certificate(models.Model):
    """Issued once a reader finishes every lesson of a course. Anyone can check it by code."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="+", on_delete=models.CASCADE
    )
    course = models.ForeignKey(
        Course, related_name="certificates", on_delete=models.CASCADE
    )
    code = models.CharField(max_length=16, unique=True, default=new_certificate_code)
    name = models.CharField(
        max_length=150, help_text="The name printed on it, from Open Word Bible."
    )
    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-issued_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "course"], name="certificate_unique"
            )
        ]

    def __str__(self):
        return f"{self.code}: {self.name}, {self.course.title}"


class Presentation(Entry):
    """Slides for a small group or class, shown on the site and downloadable.

    `body` holds the slides in Markdown: each slide starts with a `## Title`
    line, slides are separated by a line holding only `---`, and anything after
    a line `Notes:` is speaker notes.
    """

    audience = models.CharField(
        max_length=120, blank=True, help_text='e.g. "Small groups" or "Youth"'
    )

    class Meta(Entry.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="presentation_slug_language"
            )
        ]


class ReadingPlan(Entry):
    """Days of Bible reading; `body` introduces the plan."""

    class Audience(models.TextChoices):
        SEEKERS = "seekers"
        NEW_BELIEVERS = "new_believers"
        EVERYONE = "everyone"

    audience = models.CharField(
        max_length=20, choices=Audience.choices, default=Audience.EVERYONE
    )

    class Meta(Entry.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["slug", "language"], name="readingplan_slug_language"
            )
        ]


class PlanDay(models.Model):
    plan = models.ForeignKey(ReadingPlan, related_name="days", on_delete=models.CASCADE)
    day = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=200)
    passages = models.JSONField(default=list, help_text='e.g. ["JHN.3.1-21"]')
    note = models.TextField(blank=True, help_text="A few sentences to read with it.")

    class Meta:
        ordering = ["day"]
        constraints = [
            models.UniqueConstraint(fields=["plan", "day"], name="plan_day_unique")
        ]

    def __str__(self):
        return f"Day {self.day}: {self.title}"


class PlanDayCompletion(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="+", on_delete=models.CASCADE
    )
    day = models.ForeignKey(
        PlanDay, related_name="completions", on_delete=models.CASCADE
    )
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "day"], name="plan_day_done_unique")
        ]
