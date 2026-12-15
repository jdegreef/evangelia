from django.conf import settings
from django.contrib import admin
from django.utils.html import format_html

from .models import Feedback


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("created_at", "kind", "page", "language", "status", "short")
    list_filter = ("status", "kind", "language")
    list_editable = ("status",)
    search_fields = ("path", "message", "email")
    readonly_fields = ("path", "language", "kind", "message", "email", "created_at")
    fields = readonly_fields + ("status", "note")

    @admin.display(description="Page")
    def page(self, obj):
        return format_html(
            '<a href="{}{}" target="_blank" rel="noopener">{}</a>',
            settings.SITE_URL,
            obj.path,
            obj.path,
        )

    @admin.display(description="Message")
    def short(self, obj):
        return obj.message[:80]

    def has_add_permission(self, request):
        return False
