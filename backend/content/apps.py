from django.apps import AppConfig


class ContentConfig(AppConfig):
    name = "content"

    def ready(self):
        from search.registry import Searchable, register

        from .models import Article, Entry, Guide, Story, TopicTranslation

        def published(model):
            return lambda language: model.objects.filter(
                language=language, status=Entry.Status.PUBLISHED
            )

        # Topic pages gather questions, courses, plans, articles, guides and
        # testimonies (/topics/<slug>/). A topic counts as published in a
        # language once its summary is written there: without one the page is
        # only a list, kept out of search results (noindex) and the sitemap.
        register(
            Searchable(
                kind="topics",
                published=lambda language: (
                    TopicTranslation.objects.filter(language=language)
                    .exclude(summary="")
                    .select_related("topic")
                ),
                path=lambda row: f"/topics/{row.topic.slug}/",
                fields={"question": "A", "name": "A", "summary": "B"},
                title=lambda row: row.question or row.name,
                updated=lambda row: None,
            )
        )
        register(
            Searchable(
                kind="articles",
                published=published(Article),
                path=lambda row: f"/articles/{row.slug}/",
            )
        )
        register(
            Searchable(
                kind="guides",
                published=published(Guide),
                path=lambda row: f"/guides/{row.slug}/",
            )
        )
        # Testimonies are the Story model, served as /testimonies/<slug>/.
        register(
            Searchable(
                kind="testimonies",
                published=published(Story),
                path=lambda row: f"/testimonies/{row.slug}/",
                fields={
                    "title": "A",
                    "summary": "B",
                    "person_name": "B",
                    "place": "B",
                    "body": "C",
                    "before": "C",
                    "turning_point": "C",
                    "after": "C",
                },
                extra=lambda row: {"category": row.category},
            )
        )
