from django.conf import settings
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from scripture import bible

from .models import Resource

LIST_FIELDS = ["slug", "kind", "title", "summary", "order"]


def _language(request) -> str:
    language = request.query_params.get("language", "en")
    if language not in settings.CONTENT_LANGUAGES:
        raise Http404("No such language")
    return language


def _published(language):
    return Resource.objects.filter(language=language, status=Resource.Status.PUBLISHED)


def _passage(ref, language):
    """The verses of a reference in the page's language, or None if it can't be read."""
    try:
        found = bible.passage(ref, language)
    except (bible.BadReference, LookupError):
        return None
    return {"ref": ref, "verses": found["verses"]}


@api_view(["GET"])
def resource_list(request):
    rows = _published(_language(request))
    if kind := request.query_params.get("kind"):
        rows = rows.filter(kind=kind)
    return Response(
        {"results": [{f: getattr(r, f) for f in LIST_FIELDS} for r in rows]}
    )


@api_view(["GET"])
def resource_detail(request, slug):
    language = _language(request)
    row = _published(language).prefetch_related("sections").filter(slug=slug).first()
    if row is None:
        raise Http404
    # The verse text comes with the page, in its language, so a printed tract
    # or a page read offline carries the Scripture it points to.
    data = {
        f: getattr(row, f)
        for f in [
            *LIST_FIELDS,
            "language",
            "intro",
            "closing",
            "share_text",
            "updated_at",
        ]
    }
    data["card"] = _passage(row.card_ref, language) if row.card_ref else None
    data["sections"] = [
        {
            "heading": s.heading,
            "body": s.body,
            "passages": [p for ref in s.refs if (p := _passage(ref, language))],
        }
        for s in row.sections.all()
    ]
    data["languages"] = sorted(
        Resource.objects.filter(
            slug=slug, status=Resource.Status.PUBLISHED
        ).values_list("language", flat=True)
    )
    return Response(data)
