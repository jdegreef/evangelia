from django.contrib import admin

from editorial.admin import EditorialAdmin

from .models import Article, Guide, Story, Topic, TopicTranslation


class TopicTranslationInline(admin.TabularInline):
    model = TopicTranslation
    extra = 1


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ["slug", "order"]
    inlines = [TopicTranslationInline]


# Drafts, publishing, translations: editorial/workflow.py.
EntryAdmin = EditorialAdmin

admin.site.register(Article, EntryAdmin)
admin.site.register(Guide, EntryAdmin)


@admin.register(Story)
class StoryAdmin(EntryAdmin):
    list_display = [*EntryAdmin.list_display, "theme"]
    list_filter = [*EntryAdmin.list_filter, "theme"]
