"""The editorial workflow shared by every kind of content in the admin.

Three groups (made by `ensure_groups`, run on every deploy):

- **Writers** write and edit drafts in any language.
- **Translators** do the same, and start translations with the
  "Start a translation" action, which copies a piece (with a course's lessons
  and quiz, or a plan's days) into another language as a draft.
- **Editors** also publish and unpublish.

Only editors, superusers and the Open Word Bible accounts in ADMIN_EMAILS can
publish: when anyone else saves a piece as published, it stays a draft.
"""

from django.conf import settings
from django.contrib.auth.models import Group, Permission

WRITERS, TRANSLATORS, EDITORS = "Writers", "Translators", "Editors"

# app label -> models the groups work on.
CONTENT_MODELS = {
    "content": [
        "topic",
        "topictranslation",
        "article",
        "guide",
        "story",
        "testimonycollection",
        "testimonycollectiontranslation",
        "testimonysubmission",
    ],
    "share": ["resource", "section"],
    "learn": [
        "course",
        "lesson",
        "quizquestion",
        "presentation",
        "readingplan",
        "planday",
    ],
}


def can_publish(user) -> bool:
    if not (user and user.is_authenticated and user.is_active):
        return False
    return (
        user.is_superuser
        or (user.email or "").lower() in settings.ADMIN_EMAILS
        or user.groups.filter(name=EDITORS).exists()
    )


def ensure_groups() -> None:
    """Make the three groups and give them their permissions. Safe to rerun."""
    actions = {
        WRITERS: ["view", "add", "change"],
        TRANSLATORS: ["view", "add", "change"],
        EDITORS: ["view", "add", "change", "delete"],
    }
    for name, verbs in actions.items():
        group, _ = Group.objects.get_or_create(name=name)
        codenames = [
            f"{verb}_{model}"
            for models in CONTENT_MODELS.values()
            for model in models
            for verb in verbs
        ]
        perms = Permission.objects.filter(
            content_type__app_label__in=CONTENT_MODELS, codename__in=codenames
        )
        group.permissions.add(*perms)
        if name == EDITORS:
            group.permissions.add(
                *Permission.objects.filter(
                    content_type__app_label="learn",
                    codename__in=["view_certificate", "view_lessoncompletion"],
                )
            )
