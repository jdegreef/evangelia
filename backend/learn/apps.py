from django.apps import AppConfig


class LearnConfig(AppConfig):
    name = "learn"
    verbose_name = "Courses, presentations and reading plans"

    def ready(self):
        # Site search, the sitemap and the weekly email (search/registry.py).
        from search.registry import Searchable, register

        from .models import Course, Lesson, Presentation, ReadingPlan

        def published(model):
            return lambda language: model.objects.filter(
                language=language, status="published"
            )

        register(
            Searchable(
                kind="courses",
                published=published(Course),
                path=lambda row: f"/courses/{row.slug}/",
                boost=1.2,
            )
        )
        register(
            Searchable(
                kind="lessons",
                published=lambda language: Lesson.objects.filter(
                    course__language=language, course__status="published"
                ).select_related("course"),
                path=lambda row: f"/courses/{row.course.slug}/{row.slug}/",
                extra=lambda row: {"course": row.course.title},
                updated=lambda row: row.course.updated_at,
            )
        )
        register(
            Searchable(
                kind="plans",
                published=published(ReadingPlan),
                path=lambda row: f"/plans/{row.slug}/",
            )
        )
        register(
            Searchable(
                kind="presentations",
                published=published(Presentation),
                path=lambda row: f"/presentations/{row.slug}/",
            )
        )
