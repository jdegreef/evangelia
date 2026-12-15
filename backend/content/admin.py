from django.contrib import admin, messages
from django.utils import timezone

from editorial.admin import EditorialAdmin

from .models import (
    Article,
    Guide,
    Story,
    TestimonyCollection,
    TestimonyCollectionTranslation,
    TestimonySubmission,
    Topic,
    TopicTranslation,
)


class TopicTranslationInline(admin.TabularInline):
    model = TopicTranslation
    extra = 1


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ["slug", "order"]
    search_fields = ["slug", "translations__name", "translations__question"]
    inlines = [TopicTranslationInline]


# Drafts, publishing, translations: editorial/workflow.py.
EntryAdmin = EditorialAdmin

admin.site.register(Article, EntryAdmin)
admin.site.register(Guide, EntryAdmin)


@admin.register(Story)
class StoryAdmin(EntryAdmin):
    list_display = [
        "title",
        "language",
        "category",
        "status",
        "verification",
        "featured_from",
        "follow_up_on",
        "prayed_count",
        "encouraged_count",
    ]
    list_filter = [
        *EntryAdmin.list_filter,
        "category",
        "background",
        "verification",
        "protect_identity",
        "consent_on_file",
    ]
    search_fields = [*EntryAdmin.search_fields, "person_name", "place", "source"]
    readonly_fields = ["prayed_count", "encouraged_count"]
    fieldsets = [
        (
            None,
            {
                "fields": [
                    "title",
                    "slug",
                    "language",
                    "status",
                    "published_at",
                    "summary",
                ]
            },
        ),
        (
            "Who, where, when",
            {
                "fields": [
                    "category",
                    "background",
                    "person_name",
                    "protect_identity",
                    "country",
                    "place",
                    "year",
                ]
            },
        ),
        (
            "The story",
            {
                "description": "Before, turning point, after; or the whole story in the body. "
                "Point to Christ, not to the person or a ministry (docs/testimonies.md).",
                "fields": [
                    "before",
                    "turning_point",
                    "after",
                    "body",
                    "key_verse",
                    "passages",
                ],
            },
        ),
        ("Media", {"fields": ["video_url", "audio_url", "image_url"]}),
        (
            "Source and trust",
            {
                "fields": [
                    "source",
                    "source_url",
                    "verification",
                    "verification_note",
                    "consent_on_file",
                ]
            },
        ),
        (
            "Editorial (never shown)",
            {
                "fields": [
                    "reviewed_by",
                    "reviewed_at",
                    "follow_up_on",
                    "editor_notes",
                    "featured_from",
                    "source_type",
                ]
            },
        ),
        (
            "Links",
            {"fields": ["topics", "ochorus_links", "prayed_count", "encouraged_count"]},
        ),
    ]
    actions = [*EntryAdmin.actions, "feature_today"]

    @admin.action(description="Feature from today")
    def feature_today(self, request, queryset):
        queryset.update(featured_from=timezone.localdate())


class CollectionTranslationInline(admin.TabularInline):
    model = TestimonyCollectionTranslation
    extra = 1


@admin.register(TestimonyCollection)
class TestimonyCollectionAdmin(admin.ModelAdmin):
    list_display = ["slug", "order"]
    inlines = [CollectionTranslationInline]


@admin.register(TestimonySubmission)
class TestimonySubmissionAdmin(admin.ModelAdmin):
    list_display = [
        "__str__",
        "language",
        "category",
        "country",
        "status",
        "at_risk",
        "prefers_call",
        "created_at",
    ]
    list_filter = [
        "status",
        "language",
        "category",
        "at_risk",
        "prefers_call",
        "anonymous",
    ]
    search_fields = ["name", "email", "title", "story", "turning_point", "church"]
    readonly_fields = ["created_at", "consent_publish", "consent_contact"]
    actions = ["make_draft"]

    @admin.action(description="Make a draft testimony from it")
    def make_draft(self, request, queryset):
        made = 0
        for sub in queryset.filter(testimony__isnull=True):
            slug = f"submission-{sub.pk}"
            story = Story.objects.create(
                slug=slug,
                language=sub.language,
                title=sub.title or f"Testimony {sub.pk}",
                category=sub.category or Story.Category.CONVERSION,
                person_name="" if sub.anonymous else sub.name,
                protect_identity=sub.at_risk,
                before=sub.before,
                turning_point=sub.turning_point,
                after=sub.after,
                body=sub.story,
                video_url=sub.media_url,
                source=f"Testimony sent to Evangelia on {sub.created_at:%Y-%m-%d}"
                + ("" if sub.anonymous else f" by {sub.name}"),
                consent_on_file=sub.consent_publish,
                editor_notes=f"From submission {sub.pk}. Church: {sub.church or 'none given'}."
                + (f" Their verse: {sub.key_verse}." if sub.key_verse else ""),
            )
            sub.testimony = story
            sub.status = TestimonySubmission.Status.DRAFTED
            sub.save(update_fields=["testimony", "status"])
            made += 1
        self.message_user(
            request,
            f"{made} draft testimonies made. Interview, edit and verify before publishing.",
            messages.SUCCESS,
        )
