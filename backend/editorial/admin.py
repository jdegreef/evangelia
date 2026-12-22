"""Admin pieces for the editorial workflow (editorial/workflow.py)."""

from django.conf import settings
from django.contrib import admin, messages
from django.db import transaction
from django.utils import timezone
from django.utils.html import format_html_join

from .workflow import can_publish

LANGUAGE_NAMES = {
    "en": "English",
    "es": "Spanish",
    "pt": "Portuguese",
    "fr": "French",
    "id": "Indonesian",
    "sw": "Swahili",
    "hi": "Hindi",
    "zh": "Simplified Chinese",
    "ar": "Arabic",
    "fa": "Farsi",
    "tl": "Tagalog",
    "ko": "Korean",
    "ru": "Russian",
    "ja": "Japanese",
}


def _name(code: str) -> str:
    return LANGUAGE_NAMES.get(code, code)


class MissingTranslationFilter(admin.SimpleListFilter):
    title = "translation"
    parameter_name = "missing"

    def lookups(self, request, model_admin):
        return [(c, f"Not yet in {_name(c)}") for c in settings.CONTENT_LANGUAGES]

    def queryset(self, request, queryset):
        if not self.value():
            return queryset
        have = queryset.model.objects.filter(language=self.value()).values("slug")
        return queryset.exclude(slug__in=have)


def _publish_problem(obj) -> str | None:
    """Why this piece may not be published yet, or None."""
    if obj._meta.model_name == "story" and not (obj.source or "").strip():
        return f"“{obj.title}” needs a source before it can be published."
    return None


def _translation_action(language: str):
    def action(modeladmin, request, queryset):
        made, skipped = 0, 0
        for row in queryset:
            if (
                row.language == language
                or modeladmin.model.objects.filter(
                    slug=row.slug, language=language
                ).exists()
            ):
                skipped += 1
                continue
            with transaction.atomic():
                modeladmin.copy_to_language(row, language)
            made += 1
        if made:
            modeladmin.message_user(
                request,
                f"Started {made} {_name(language)} draft(s). Open each to translate it.",
                messages.SUCCESS,
            )
        if skipped:
            modeladmin.message_user(
                request,
                f"Skipped {skipped}: already in {_name(language)}.",
                messages.WARNING,
            )

    action.__name__ = f"start_translation_{language}"
    action.short_description = f"Start a {_name(language)} translation (copy as draft)"
    return action


class EditorialAdmin(admin.ModelAdmin):
    """For models built on content.models.Entry: one row per language sharing a slug."""

    list_display = ["title", "slug", "language", "status", "translations", "updated_at"]
    list_filter = ["language", "status", "source_type", MissingTranslationFilter]
    search_fields = ["title", "slug", "summary"]
    filter_horizontal = ["topics"]
    prepopulated_fields = {"slug": ["title"]}
    actions = ["publish", "unpublish"]

    def get_actions(self, request):
        found = super().get_actions(request)
        if not can_publish(request.user):
            found.pop("publish", None)
            found.pop("unpublish", None)
        for code in settings.CONTENT_LANGUAGES:
            fn = _translation_action(code)
            found[fn.__name__] = (fn, fn.__name__, fn.short_description)
        return found

    @admin.display(description="In languages")
    def translations(self, obj):
        rows = self.model.objects.filter(slug=obj.slug).values_list(
            "language", "status"
        )
        return format_html_join(
            " ",
            '<span title="{}" style="{}">{}</span>',
            (
                (
                    status,
                    "font-weight:bold" if status == "published" else "opacity:.6",
                    code,
                )
                for code, status in sorted(rows)
            ),
        )

    @admin.action(description="Publish the selected pieces")
    def publish(self, request, queryset):
        done = 0
        for obj in queryset:
            if problem := _publish_problem(obj):
                self.message_user(request, problem, messages.ERROR)
                continue
            obj.status = "published"
            obj.published_at = obj.published_at or timezone.now()
            obj.save(update_fields=["status", "published_at", "updated_at"])
            done += 1
        if done:
            self.message_user(request, f"Published {done}.", messages.SUCCESS)

    @admin.action(description="Unpublish (back to draft)")
    def unpublish(self, request, queryset):
        n = queryset.update(status="draft")
        self.message_user(request, f"Moved {n} back to draft.", messages.SUCCESS)

    def save_model(self, request, obj, form, change):
        if obj.status == "published":
            problem = _publish_problem(obj)
            if not can_publish(request.user):
                problem = "Saved as a draft: an editor will publish it."
            if problem:
                obj.status = "draft"
                self.message_user(request, problem, messages.WARNING)
            else:
                obj.published_at = obj.published_at or timezone.now()
        super().save_model(request, obj, form, change)

    def copy_to_language(self, row, language):
        """Copy a row into another language as a draft; subclasses copy children too."""
        topics = list(row.topics.all())
        copy = self.model.objects.get(pk=row.pk)
        copy.pk = None
        copy._state.adding = True
        copy.language = language
        copy.status = "draft"
        copy.published_at = None
        # A review covers the words that were checked, not a translation of them.
        if hasattr(copy, "reviewed_by"):
            copy.reviewed_by, copy.reviewed_at = "", None
        copy.save()
        copy.topics.set(topics)
        self.copy_children(row, copy)
        return copy

    def copy_children(self, source, copy):
        pass
