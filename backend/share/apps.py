from django.apps import AppConfig


class ShareConfig(AppConfig):
    name = "share"
    verbose_name = "Sharing the faith"

    def ready(self):
        from search.registry import Searchable, register

        from .models import Resource

        register(
            Searchable(
                kind="share",
                published=lambda language: Resource.objects.filter(
                    language=language, status=Resource.Status.PUBLISHED
                ),
                # The next-steps page has its own address; the rest are /share/<slug>/.
                path=lambda row: (
                    "/next-steps/"
                    if row.kind == Resource.Kind.NEXT_STEPS
                    else f"/share/{row.slug}/"
                ),
                fields={"title": "A", "summary": "B", "intro": "C", "closing": "C"},
                extra=lambda row: {"share_kind": row.kind},
            )
        )
