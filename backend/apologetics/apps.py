from django.apps import AppConfig


class ApologeticsConfig(AppConfig):
    name = "apologetics"
    verbose_name = "Apologetics"

    def ready(self):
        from search.registry import Searchable, register

        from .models import Question, Status, Study

        def published(model):
            return lambda language: model.objects.filter(
                language=language, status=Status.PUBLISHED
            )

        # The Questions hub's answers are what most searchers want, so they rank first.
        register(
            Searchable(
                kind="questions",
                published=published(Question),
                path=lambda row: f"/questions/{row.slug}/",
                fields={
                    "title": "A",
                    "summary": "B",
                    "short_answer": "B",
                    "body": "C",
                },
                extra=lambda row: {"category": row.category},
                boost=1.5,
            )
        )
        register(
            Searchable(
                kind="studies",
                published=published(Study),
                path=lambda row: f"{STUDY_PATHS[row.section]}{row.slug}/",
                extra=lambda row: {"section": row.section},
            )
        )


# Where each study section lives on the site (frontend sections.ts).
STUDY_PATHS = {
    "path": "/why-i-believe/",
    "compare": "/compare/",
    "evidence": "/evidence/",
}
