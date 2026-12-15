from django.contrib import admin, messages
from django.http import HttpResponse
from django.urls import path, reverse
from django.utils.html import format_html

from .emails import render_digest
from .models import Digest, Subscriber


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ["email", "language", "status", "created_at", "confirmed_at"]
    list_filter = ["status", "language"]
    search_fields = ["email"]
    readonly_fields = [
        "token",
        "created_at",
        "confirm_sent_at",
        "confirmed_at",
        "unsubscribed_at",
    ]


@admin.register(Digest)
class DigestAdmin(admin.ModelAdmin):
    list_display = [
        "send_on",
        "language",
        "question",
        "story",
        "verse",
        "status",
        "preview",
    ]
    list_filter = ["status", "language"]
    autocomplete_fields = ["question", "story"]
    readonly_fields = ["sent_at", "preview"]
    actions = ["mark_ready"]

    def get_urls(self):
        return [
            path(
                "<int:pk>/preview/",
                self.admin_site.admin_view(self.preview_view),
                name="newsletter_digest_preview",
            ),
            *super().get_urls(),
        ]

    def preview_view(self, request, pk):
        return HttpResponse(render_digest(Digest.objects.get(pk=pk))["html"])

    @admin.display(description="Preview")
    def preview(self, digest):
        if not digest.pk:
            return "-"
        url = reverse("admin:newsletter_digest_preview", args=[digest.pk])
        return format_html('<a href="{}" target="_blank">Preview</a>', url)

    @admin.action(description="Mark ready to send")
    def mark_ready(self, request, queryset):
        n = queryset.filter(status=Digest.Status.DRAFT).update(
            status=Digest.Status.READY
        )
        self.message_user(request, f"{n} marked ready.", messages.SUCCESS)
