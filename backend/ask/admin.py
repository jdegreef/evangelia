from django.contrib import admin

from .models import AskedQuestion


@admin.register(AskedQuestion)
class AskedQuestionAdmin(admin.ModelAdmin):
    """What readers ask: a list of the questions the site should answer next."""

    list_display = ("created_at", "short", "language", "outcome", "cost_usd")
    list_filter = ("outcome", "language")
    search_fields = ("question", "answer")
    readonly_fields = [f.name for f in AskedQuestion._meta.fields]

    def has_add_permission(self, request):
        return False

    @admin.display(description="Question")
    def short(self, obj):
        return obj.question[:90]
