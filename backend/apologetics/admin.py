from django.contrib import admin

from .models import Question, Study, Term


class PieceAdmin(admin.ModelAdmin):
    list_display = ["title", "slug", "language", "status", "order"]
    list_filter = ["language", "status"]
    search_fields = ["title", "slug", "summary", "body"]
    prepopulated_fields = {"slug": ["title"]}


@admin.register(Question)
class QuestionAdmin(PieceAdmin):
    list_display = [*PieceAdmin.list_display, "category"]
    list_filter = [*PieceAdmin.list_filter, "category"]


@admin.register(Study)
class StudyAdmin(PieceAdmin):
    list_display = [*PieceAdmin.list_display, "section"]
    list_filter = [*PieceAdmin.list_filter, "section"]


admin.site.register(Term, PieceAdmin)
