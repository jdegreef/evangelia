from django.conf import settings
from django.db.models import Prefetch
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import serializers as s
from .models import Article, Entry, Guide, Story, Topic, TopicTranslation

KINDS = {
    "articles": (Article, s.ArticleListSerializer, s.ArticleSerializer),
    "guides": (Guide, s.GuideListSerializer, s.GuideSerializer),
    "stories": (Story, s.StoryListSerializer, s.StorySerializer),
}


def _language(request) -> str:
    language = request.query_params.get("language", "en")
    if language not in settings.CONTENT_LANGUAGES:
        raise Http404("No such language")
    return language


def _published(model, language):
    return model.objects.filter(language=language, status=Entry.Status.PUBLISHED)


@api_view(["GET"])
def entry_list(request, kind):
    model, list_serializer, _ = KINDS[kind]
    rows = _published(model, _language(request))
    if kind == "stories" and (theme := request.query_params.get("theme")):
        rows = rows.filter(theme=theme)
    return Response({"results": list_serializer(rows, many=True).data})


@api_view(["GET"])
def entry_detail(request, kind, slug):
    model, _, serializer = KINDS[kind]
    row = (
        _published(model, _language(request))
        .prefetch_related("topics")
        .filter(slug=slug)
        .first()
    )
    if row is None:
        raise Http404
    data = serializer(row).data
    # The languages this piece is published in, so the site's language
    # switcher links only to pages that exist (there is no English fallback).
    data["languages"] = sorted(
        model.objects.filter(slug=slug, status=Entry.Status.PUBLISHED).values_list(
            "language", flat=True
        )
    )
    return Response(data)


def _topics(language):
    return Topic.objects.prefetch_related(
        Prefetch(
            "translations", queryset=TopicTranslation.objects.filter(language=language)
        )
    )


@api_view(["GET"])
def topic_list(request):
    language = _language(request)
    found = [s.topic_json(t, language) for t in _topics(language)]
    return Response({"results": [t for t in found if t]})


@api_view(["GET"])
def topic_detail(request, slug):
    language = _language(request)
    topic = _topics(language).filter(slug=slug).first()
    data = s.topic_json(topic, language) if topic else None
    if data is None:
        raise Http404
    data["languages"] = sorted(
        TopicTranslation.objects.filter(topic=topic).values_list("language", flat=True)
    )
    for kind, (model, list_serializer, _) in KINDS.items():
        data[kind] = list_serializer(
            _published(model, language).filter(topics=topic), many=True
        ).data
    return Response(data)
