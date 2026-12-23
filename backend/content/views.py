from django.conf import settings
from django.db.models import F, Prefetch, Q
from django.http import Http404
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from . import serializers as s
from .links import topic_pieces
from .models import (
    Article,
    Entry,
    Guide,
    Story,
    TestimonyCollection,
    TestimonyCollectionTranslation,
    Topic,
    TopicTranslation,
)

KINDS = {
    "articles": (Article, s.ArticleListSerializer, s.ArticleSerializer),
    "guides": (Guide, s.GuideListSerializer, s.GuideSerializer),
    "testimonies": (Story, s.StoryListSerializer, s.StorySerializer),
}
RELATED = 3


def _language(request) -> str:
    language = request.query_params.get("language", "en")
    if language not in settings.CONTENT_LANGUAGES:
        raise Http404("No such language")
    return language


def _published(model, language):
    return model.objects.filter(language=language, status=Entry.Status.PUBLISHED)


def _filter_testimonies(rows, params):
    """?category=, ?background=, ?country=, ?decade=1990, ?media=video|audio|written (not ?format=, which DRF keeps)."""
    for field in ("category", "background", "country"):
        if value := params.get(field):
            rows = rows.filter(**{field: value})
    if (decade := params.get("decade", "")).isdigit():
        start = int(decade) // 10 * 10
        rows = rows.filter(year__gte=start, year__lt=start + 10)
    match params.get("media"):
        case "video":
            rows = rows.exclude(video_url="")
        case "audio":
            rows = rows.exclude(audio_url="")
        case "written":
            rows = rows.filter(video_url="", audio_url="")
    return rows


@api_view(["GET"])
def entry_list(request, kind):
    model, list_serializer, _ = KINDS[kind]
    rows = _published(model, _language(request))
    if kind == "testimonies":
        rows = _filter_testimonies(rows, request.query_params)
    return Response({"results": list_serializer(rows, many=True).data})


def _related_testimonies(story: Story, language: str):
    """Testimonies that share a topic, then a category, then a background,
    then the newest."""
    others = _published(Story, language).exclude(pk=story.pk)
    topic_ids = list(story.topics.values_list("pk", flat=True))
    found: list[Story] = []
    for q in (
        Q(topics__in=topic_ids) if topic_ids else None,
        Q(category=story.category),
        Q(background=story.background) if story.background else None,
        Q(),
    ):
        if q is None or len(found) >= RELATED:
            continue
        found += (
            others.filter(q)
            .exclude(pk__in=[f.pk for f in found])
            .distinct()[: RELATED - len(found)]
        )
    return found


def _further_reading(kind: str, row: Entry, language: str) -> dict:
    """Articles and guides to read next: those on the same topics, then, so
    every piece links on to others (for readers and search engines alike),
    the newest of its own kind."""
    topics = list(row.topics.all())
    data = {}
    for other in ("articles", "guides"):
        other_model, other_list, _ = KINDS[other]
        rows = _published(other_model, language)
        if other == kind:
            rows = rows.exclude(pk=row.pk)
        found = (
            list(rows.filter(topics__in=topics).distinct()[:RELATED]) if topics else []
        )
        if other == kind and len(found) < RELATED:
            found += rows.exclude(pk__in=[f.pk for f in found])[: RELATED - len(found)]
        data[f"related_{other}"] = other_list(found, many=True).data
    return data


@api_view(["GET"])
def entry_detail(request, kind, slug):
    language = _language(request)
    model, list_serializer, serializer = KINDS[kind]
    row = (
        _published(model, language)
        .prefetch_related("topics__translations")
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
    if kind in ("articles", "guides"):
        data.update(_further_reading(kind, row, language))
    if kind == "testimonies":
        data["related"] = list_serializer(
            _related_testimonies(row, language), many=True
        ).data
        # Answers and guides on the same questions, e.g. a story of a Muslim
        # coming to faith leads to the articles on the deity of Christ.
        topics = list(row.topics.all())
        for other in ("articles", "guides"):
            other_model, other_list, _ = KINDS[other]
            data[f"related_{other}"] = (
                other_list(
                    _published(other_model, language)
                    .filter(topics__in=topics)
                    .distinct()[:RELATED],
                    many=True,
                ).data
                if topics
                else []
            )
    return Response(data)


@api_view(["GET"])
def featured_testimony(request):
    """The testimony featured now: the newest `featured_from` not in the future,
    else the newest testimony. The site is rebuilt to move it on."""
    rows = _published(Story, _language(request))
    row = (
        rows.filter(featured_from__lte=timezone.localdate())
        .order_by("-featured_from", "-published_at")
        .first()
    ) or rows.first()
    if row is None:
        raise Http404
    return Response(s.StoryListSerializer(row).data)


class PostThrottle(ScopedRateThrottle):
    """Counts only POSTs, so reading counts on every page costs nothing."""

    def allow_request(self, request, view):
        return request.method != "POST" or super().allow_request(request, view)


@api_view(["GET", "POST"])
@throttle_classes([PostThrottle])
def testimony_responses(request, slug):
    """GET the prayer and encouragement counts; POST {"response": "prayed" |
    "encouraged"} to add one. The site remembers in the browser what a reader
    already pressed."""
    rows = _published(Story, _language(request)).filter(slug=slug)
    if request.method == "POST":
        field = {"prayed": "prayed_count", "encouraged": "encouraged_count"}.get(
            request.data.get("response")
        )
        if field is None:
            return Response(
                {"response": "Use prayed or encouraged."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not rows.update(**{field: F(field) + 1}):
            raise Http404
    counts = rows.values("prayed_count", "encouraged_count").first()
    if counts is None:
        raise Http404
    return Response(
        {"prayed": counts["prayed_count"], "encouraged": counts["encouraged_count"]}
    )


testimony_responses.cls.throttle_scope = "testimony_responses"


@api_view(["POST"])
@throttle_classes([ScopedRateThrottle])
def submit_testimony(request):
    """A reader's own story, from "Share your story". Kept private for editors."""
    serializer = s.TestimonySubmissionSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    if serializer.validated_data.get("website"):
        # The hidden field was filled in: a bot. Say thanks and keep nothing.
        return Response({"ok": True}, status=status.HTTP_201_CREATED)
    serializer.save()
    return Response({"ok": True}, status=status.HTTP_201_CREATED)


submit_testimony.cls.throttle_scope = "testimony_submissions"


def _collections(language):
    return TestimonyCollection.objects.prefetch_related(
        Prefetch(
            "translations",
            queryset=TestimonyCollectionTranslation.objects.filter(language=language),
        )
    )


def _collection_json(collection, language, with_testimonies=False):
    t = next(iter(collection.translations.all()), None)
    if t is None:
        return None
    by_slug = {
        row.slug: row
        for row in _published(Story, language).filter(slug__in=collection.story_slugs)
    }
    rows = [by_slug[slug] for slug in collection.story_slugs if slug in by_slug]
    data = {
        "slug": collection.slug,
        "title": t.title,
        "description": t.description,
        "count": len(rows),
    }
    if with_testimonies:
        data["testimonies"] = s.StoryListSerializer(rows, many=True).data
    return data


@api_view(["GET"])
def collection_list(request):
    language = _language(request)
    found = [_collection_json(c, language) for c in _collections(language)]
    return Response({"results": [c for c in found if c and c["count"]]})


@api_view(["GET"])
def collection_detail(request, slug):
    language = _language(request)
    collection = _collections(language).filter(slug=slug).first()
    data = _collection_json(collection, language, True) if collection else None
    if data is None:
        raise Http404
    data["languages"] = sorted(
        TestimonyCollectionTranslation.objects.filter(
            collection=collection
        ).values_list("language", flat=True)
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
    data.update(topic_pieces(topic, language))
    return Response(data)
