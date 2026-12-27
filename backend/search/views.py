from collections import defaultdict

from django.conf import settings
from django.http import Http404
from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from scripture import lookup

from .engine import correct, same_letters, search
from .registry import searchables


class SearchThrottle(AnonRateThrottle):
    scope = "search"


def _language(request) -> str:
    language = request.query_params.get("language", "en")
    if language not in settings.CONTENT_LANGUAGES:
        raise Http404("No such language")
    return language


@api_view(["GET"])
@throttle_classes([SearchThrottle])
def site_search(request):
    """GET /api/search/?q=...&language=en[&kind=articles,stories]

    {query, corrected, results: [{kind, title, summary, path, ...}],
     scripture: {passage, verses}}

    When the words typed find nothing at all, the closest spelling the site
    knows is searched instead, and `corrected` says what that was.
    """
    language = _language(request)
    query = request.query_params.get("q", "").strip()
    kinds = [k for k in request.query_params.get("kind", "").split(",") if k]
    if not query:
        return Response(
            {
                "query": "",
                "corrected": None,
                "results": [],
                "scripture": {"passage": None, "verses": []},
            }
        )
    results = search(query, language, kinds=kinds or None)
    scripture = {"passage": None, "verses": []}
    if not kinds or "scripture" in kinds:
        scripture = lookup.find(query, language)
    corrected = None
    if not results and not scripture["passage"]:
        guess = correct(query, language)
        # A word the Bible has is spelled right, unless only its accents are missing.
        if guess and (not scripture["verses"] or same_letters(guess, query)):
            results = search(guess, language, kinds=kinds or None)
            corrected = guess if results else None
    # One common word ("tomb") matches verses all over the Bible, mostly
    # unhelpfully; show them only when the site itself has nothing.
    if results and len(query.split()) == 1:
        scripture["verses"] = []
    return Response(
        {
            "query": query,
            "corrected": corrected,
            "results": results,
            "scripture": scripture,
        }
    )


@api_view(["GET"])
def sitemap(request):
    """GET /api/search/sitemap/: every published page, with the languages it exists in.

    {results: [{path, languages: {en: lastmod, es: lastmod}}]}; the site's
    build turns it into sitemap.xml with hreflang alternates.
    """
    pages: dict[str, dict] = defaultdict(dict)
    for s in searchables():
        for language in settings.CONTENT_LANGUAGES:
            for row in s.published(language):
                updated = s.updated(row)
                pages[s.path(row)][language] = (
                    updated.date().isoformat() if updated else None
                )
    response = Response(
        {"results": [{"path": p, "languages": langs} for p, langs in pages.items()]}
    )
    response["Cache-Control"] = "public, max-age=3600"
    return response


@api_view(["GET"])
def catalog(request):
    """GET /api/search/catalog/?language=en: every published page in a language, with its title.

    {results: [{kind, title, summary, path}]}, ordered by kind then title. The
    site's build writes it into /llms.txt, the map of the site for AI
    assistants (llmstxt.org).
    """
    language = _language(request)
    results = []
    for s in searchables():
        rows = [
            {
                "kind": s.kind,
                "title": s.title(row),
                "summary": s.summary(row) or "",
                "path": s.path(row),
            }
            for row in s.published(language)
        ]
        results.extend(sorted(rows, key=lambda r: r["title"].lower()))
    response = Response({"results": results})
    response["Cache-Control"] = "public, max-age=3600"
    return response
