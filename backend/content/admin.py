from django.contrib import admin

from .models import Article, Guide, Story, Topic, TopicTranslation


class TopicTranslationInline(admin.TabularInline):
    model = TopicTranslation
    extra = 1


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ["slug", "order"]
    search_fields = ["slug", "translations__name", "translations__question"]
    inlines = [TopicTranslationInline]


class EntryAdmin(admin.ModelAdmin):
    list_display = ["title", "slug", "language", "status", "published_at"]
    list_filter = ["language", "status", "source_type"]
    search_fields = ["title", "slug", "summary"]
    filter_horizontal = ["topics"]
    prepopulated_fields = {"slug": ["title"]}


admin.site.register(Article, EntryAdmin)
admin.site.register(Guide, EntryAdmin)


@admin.register(Story)
class StoryAdmin(EntryAdmin):
    list_display = [*EntryAdmin.list_display, "theme"]
    list_filter = [*EntryAdmin.list_filter, "theme"]
