from django.contrib import admin, messages

from .emails import notify
from .models import ContactRequest


@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    list_display = (
        "created_at",
        "name",
        "about",
        "language",
        "place",
        "status",
        "replied_by",
        "notified",
    )
    list_filter = ("status", "about", "language", "created_at")
    list_editable = ("status", "replied_by")
    search_fields = ("name", "email", "place", "replied_by")
    readonly_fields = (
        "about",
        "name",
        "email",
        "place",
        "message",
        "language",
        "notified_at",
        "created_at",
    )
    fields = readonly_fields + ("status", "replied_by", "note")
    actions = ["notify_again"]

    def has_add_permission(self, request):
        return False

    @admin.display(description="Emailed to us", boolean=True)
    def notified(self, obj):
        return obj.notified_at is not None

    @admin.action(description="Email these to the people who reply, again")
    def notify_again(self, request, queryset):
        results = [notify(contact) for contact in queryset]
        failed = results.count(False)
        self.message_user(
            request,
            f"{results.count(True)} emailed, {failed} failed.",
            messages.WARNING if failed else messages.SUCCESS,
        )
