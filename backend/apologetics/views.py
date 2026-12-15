from django.conf import settings
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Question, Status, Study, Term

SUMMARY = ["slug", "title", "summary", "order"]
DETAIL = [*SUMMARY, "body", "passages", "updated_at"]


def _language(request) -> str:
    language = request.query_params.get("language", "en")
    if language not in settings.CONTENT_LANGUAGES:
        raise Http404("No such language")
    return language


def _published(model, language):
    return model.objects.filter(language=language, status=Status.PUBLISHED)


def _pick(row, fields) -> dict:
    return {f: getattr(row, f) for f in fields}


def _related(language, slugs) -> list[dict]:
    """The related questions that exist in this language, in the order given."""
    found = {q.slug: q for q in _published(Question, language).filter(slug__in=slugs)}
    return [_pick(found[s], [*SUMMARY, "category"]) for s in slugs if s in found]


def _detail(model, request, slug, fields):
    language = _language(request)
    row = _published(model, language).filter(slug=slug).first()
    if row is None:
        raise Http404
    data = _pick(row, fields)
    data["related"] = _related(language, row.related)
    # The languages this piece is published in, for the language switcher
    # (there is no English fallback).
    data["languages"] = sorted(
        model.objects.filter(slug=slug, status=Status.PUBLISHED).values_list(
            "language", flat=True
        )
    )
    return data


@api_view(["GET"])
def question_list(request):
    rows = _published(Question, _language(request))
    if category := request.query_params.get("category"):
        rows = rows.filter(category=category)
    return Response({"results": [_pick(q, [*SUMMARY, "category"]) for q in rows]})


@api_view(["GET"])
def question_detail(request, slug):
    return Response(
        _detail(
            Question,
            request,
            slug,
            [*DETAIL, "category", "short_answer", "video_url"],
        )
    )


@api_view(["GET"])
def study_list(request):
    rows = _published(Study, _language(request))
    if section := request.query_params.get("section"):
        rows = rows.filter(section=section)
    return Response({"results": [_pick(s, [*SUMMARY, "section"]) for s in rows]})


@api_view(["GET"])
def study_detail(request, slug):
    data = _detail(Study, request, slug, [*DETAIL, "section"])
    # Neighbours in the same section, for "previous" and "next" links.
    siblings = list(
        _published(Study, _language(request))
        .filter(section=data["section"])
        .values("slug", "title")
    )
    at = next(i for i, s in enumerate(siblings) if s["slug"] == slug)
    data["previous"] = siblings[at - 1] if at > 0 else None
    data["next"] = siblings[at + 1] if at + 1 < len(siblings) else None
    return Response(data)


@api_view(["GET"])
def glossary(request):
    language = _language(request)
    questions = {
        q.slug: _pick(q, ["slug", "title"]) for q in _published(Question, language)
    }
    return Response(
        {
            "results": [
                {
                    **_pick(t, ["slug", "title", "body", "passages"]),
                    "related": [questions[s] for s in t.related if s in questions],
                }
                for t in _published(Term, language)
            ]
        }
    )
