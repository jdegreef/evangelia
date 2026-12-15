"""What site search and the sitemap know about.

Search is generic: each app registers the kinds of thing it publishes, and
search, the sitemap and the weekly email read them from here. To make a new
content type searchable, register it in its app's `AppConfig.ready()`:

    from search.registry import Searchable, register

    register(Searchable(
        kind="testimonies",
        published=lambda language: Testimony.objects.filter(
            language=language, status="published"
        ),
        path=lambda row: f"/testimonies/{row.slug}/",
    ))

`fields` maps model fields to Postgres search weights (A is strongest). The
defaults suit Entry-shaped models (title, summary, body); a model without
those names sets `fields`, `title` and `summary`.
"""

from collections.abc import Callable
from dataclasses import dataclass, field

from django.db.models import Model, QuerySet


@dataclass(frozen=True)
class Searchable:
    kind: str
    # The rows the public may see in a language.
    published: Callable[[str], QuerySet]
    # The row's path on the site, without the language prefix: "/articles/x/".
    path: Callable[[Model], str]
    fields: dict[str, str] = field(
        default_factory=lambda: {"title": "A", "summary": "B", "body": "C"}
    )
    title: Callable[[Model], str] = lambda row: row.title
    summary: Callable[[Model], str] = lambda row: getattr(row, "summary", "")
    # When the row last changed, for the sitemap's <lastmod>.
    updated: Callable[[Model], object] = lambda row: getattr(row, "updated_at", None)
    # Extra fields for the search result, e.g. a testimony's category.
    extra: Callable[[Model], dict] = lambda row: {}
    # Higher sorts first among equally relevant results.
    boost: float = 1.0


_registry: dict[str, Searchable] = {}


def register(searchable: Searchable) -> None:
    _registry[searchable.kind] = searchable


def searchables() -> list[Searchable]:
    return list(_registry.values())
