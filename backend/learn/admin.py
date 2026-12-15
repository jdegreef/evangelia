from django.contrib import admin
from django.db.models import Count

from editorial.admin import EditorialAdmin

from .models import (
    Certificate,
    Course,
    Lesson,
    LessonCompletion,
    PlanDay,
    Presentation,
    QuizQuestion,
    ReadingPlan,
)


class LessonInline(admin.TabularInline):
    model = Lesson
    fields = ["order", "title", "slug", "minutes"]
    prepopulated_fields = {"slug": ["title"]}
    show_change_link = True
    extra = 0


@admin.register(Course)
class CourseAdmin(EditorialAdmin):
    list_display = [*EditorialAdmin.list_display, "lesson_count", "certificates_issued"]
    list_filter = [*EditorialAdmin.list_filter, "level"]
    inlines = [LessonInline]

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .annotate(
                n_lessons=Count("lessons", distinct=True),
                n_certificates=Count("certificates", distinct=True),
            )
        )

    @admin.display(description="Lessons", ordering="n_lessons")
    def lesson_count(self, obj):
        return obj.n_lessons

    @admin.display(description="Certificates", ordering="n_certificates")
    def certificates_issued(self, obj):
        return obj.n_certificates

    def copy_children(self, source, copy):
        for lesson in source.lessons.prefetch_related("questions"):
            questions = list(lesson.questions.all())
            lesson.pk = None
            lesson._state.adding = True
            lesson.course = copy
            lesson.save()
            for q in questions:
                q.pk = None
                q._state.adding = True
                q.lesson = lesson
                q.save()


class QuizQuestionInline(admin.StackedInline):
    model = QuizQuestion
    fields = ["order", "prompt", "choices", "answer", "explanation"]
    extra = 0


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ["title", "course", "order", "minutes", "finished_by"]
    list_filter = ["course__language", "course"]
    search_fields = ["title", "slug", "course__title"]
    prepopulated_fields = {"slug": ["title"]}
    inlines = [QuizQuestionInline]

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("course")
            .annotate(n_done=Count("completions"))
        )

    @admin.display(description="Finished by", ordering="n_done")
    def finished_by(self, obj):
        return obj.n_done


@admin.register(Presentation)
class PresentationAdmin(EditorialAdmin):
    pass


class PlanDayInline(admin.StackedInline):
    model = PlanDay
    fields = ["day", "title", "passages", "note"]
    extra = 0


@admin.register(ReadingPlan)
class ReadingPlanAdmin(EditorialAdmin):
    list_filter = [*EditorialAdmin.list_filter, "audience"]
    inlines = [PlanDayInline]

    def copy_children(self, source, copy):
        for day in source.days.all():
            day.pk = None
            day._state.adding = True
            day.plan = copy
            day.save()


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "course", "issued_at"]
    list_filter = ["course"]
    search_fields = ["code", "name", "user__email"]
    readonly_fields = ["user", "course", "code", "name", "issued_at"]

    def has_add_permission(self, request):
        return False


@admin.register(LessonCompletion)
class LessonCompletionAdmin(admin.ModelAdmin):
    list_display = ["lesson", "score", "completed_at"]
    list_filter = ["lesson__course"]
    readonly_fields = ["user", "lesson", "score", "completed_at"]

    def has_add_permission(self, request):
        return False
