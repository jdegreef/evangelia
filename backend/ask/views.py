from django.conf import settings
from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle

from . import assistant


class AskBurstThrottle(UserRateThrottle):
    scope = "ask_burst"


class AskDailyThrottle(UserRateThrottle):
    scope = "ask_daily"


class _ThrottleOnlyPosts:
    def allow_request(self, request, view):
        return request.method != "POST" or super().allow_request(request, view)


class AskBurst(_ThrottleOnlyPosts, AskBurstThrottle):
    pass


class AskDaily(_ThrottleOnlyPosts, AskDailyThrottle):
    pass


@api_view(["GET", "POST"])
@throttle_classes([AskBurst, AskDaily])
def ask(request):
    """GET /api/ask/: {enabled}. The site shows Ask Evangelia only when it is true.

    POST /api/ask/ {question, language}: {answer, sources, outcome}.
    `answer` is Markdown with numbered links to its sources ("[[1]](/questions/x/)")
    and Scripture links ("[John 3:16](owb:JHN.3.16)"); `sources` lists the cited
    pages [{n, kind, title, path, ref?}]. `outcome` is "answered", "no_sources"
    (the site has nothing on it yet) or "declined". 503 {code} when the assistant
    is off ("off"), a spending limit is reached ("daily", "monthly") or the API
    failed ("error"); 429 when one reader asks too often.
    """
    if request.method == "GET":
        response = Response({"enabled": assistant.enabled()})
        response["Cache-Control"] = "public, max-age=300"
        return response

    question = str(request.data.get("question", "")).strip()
    language = request.data.get("language", "en")
    if language not in settings.CONTENT_LANGUAGES:
        return Response({"code": "bad_language"}, status=400)
    if len(question) < 3:
        return Response({"code": "too_short"}, status=400)
    if len(question) > assistant.MAX_QUESTION:
        return Response({"code": "too_long"}, status=400)
    # A field people never see; bots fill it in.
    if request.data.get("website"):
        return Response({"answer": "", "sources": [], "outcome": "no_sources"})
    try:
        result = assistant.answer(question, language)
    except assistant.Unavailable as e:
        return Response({"code": e.code}, status=503)
    return Response(result.as_dict())
