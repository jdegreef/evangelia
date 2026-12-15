from django.contrib import admin
from django.utils import timezone

from .models import PrayerRequest


@admin.register(PrayerRequest)
class PrayerRequestAdmin(admin.ModelAdmin):
    list_display = ("created_at", "first_name", "short", "language", "status", "prayed")
    list_filter = ("status", "language")
    search_fields = ("first_name", "text", "email")
    readonly_fields = ("created_at", "approved_at", "prayed")
    actions = ("approve", "mark_answered", "hide")

    @admin.display(description="Request")
    def short(self, obj):
        return obj.text[:80]

    @admin.action(description="Put on the wall")
    def approve(self, request, queryset):
        queryset.update(
            status=PrayerRequest.Status.APPROVED, approved_at=timezone.now()
        )

    @admin.action(description="Mark answered (add the answer on each first)")
    def mark_answered(self, request, queryset):
        queryset.update(status=PrayerRequest.Status.ANSWERED)

    @admin.action(description="Hide from the wall")
    def hide(self, request, queryset):
        queryset.update(status=PrayerRequest.Status.HIDDEN)

    def save_model(self, request, obj, form, change):
        if obj.status != PrayerRequest.Status.PENDING and not obj.approved_at:
            obj.approved_at = timezone.now()
        super().save_model(request, obj, form, change)
