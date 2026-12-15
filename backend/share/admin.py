from django.contrib import admin

from .models import Resource, Section


class SectionInline(admin.StackedInline):
    model = Section
    extra = 0


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ["title", "slug", "language", "kind", "order", "status"]
    list_filter = ["kind", "language", "status"]
    search_fields = ["title", "slug", "summary"]
    prepopulated_fields = {"slug": ["title"]}
    inlines = [SectionInline]
