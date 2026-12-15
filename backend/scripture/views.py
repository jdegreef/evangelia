from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import bible


@api_view(["GET"])
def passage(request):
    ref = request.query_params.get("ref", "")
    language = request.query_params.get("language", "en")
    if language not in bible.languages():
        raise Http404("No Open Word Bible text in that language here")
    try:
        data = bible.passage(ref, language)
    except bible.BadReference:
        return Response(
            {
                "detail": "Give a reference like JHN.3.16 or JHN.3.16-18.",
                "code": "bad_ref",
            },
            status=400,
        )
    response = Response(data)
    response["Cache-Control"] = "public, max-age=86400"
    return response
