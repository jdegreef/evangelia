from rest_framework import serializers

from .models import Article, Guide, Story, Topic

ENTRY_LIST = ["slug", "language", "title", "summary", "published_at"]
ENTRY_DETAIL = [
    *ENTRY_LIST,
    "body",
    "source_type",
    "updated_at",
    "passages",
    "ochorus_links",
    "topics",
]


class TopicRefField(serializers.RelatedField):
    def to_representation(self, topic):
        return topic.slug


class ArticleListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Article
        fields = ENTRY_LIST


class ArticleSerializer(serializers.ModelSerializer):
    topics = TopicRefField(many=True, read_only=True)

    class Meta:
        model = Article
        fields = ENTRY_DETAIL


class GuideListSerializer(ArticleListSerializer):
    class Meta(ArticleListSerializer.Meta):
        model = Guide


class GuideSerializer(ArticleSerializer):
    class Meta(ArticleSerializer.Meta):
        model = Guide


STORY_EXTRA = ["theme", "place", "year"]


class StoryListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Story
        fields = [*ENTRY_LIST, *STORY_EXTRA]


class StorySerializer(serializers.ModelSerializer):
    topics = TopicRefField(many=True, read_only=True)

    class Meta:
        model = Story
        fields = [*ENTRY_DETAIL, *STORY_EXTRA, "source", "source_url"]


def topic_json(topic: Topic, language: str) -> dict | None:
    t = next((t for t in topic.translations.all() if t.language == language), None)
    if t is None:
        return None
    return {
        "slug": topic.slug,
        "name": t.name,
        "question": t.question,
        "summary": t.summary,
    }
