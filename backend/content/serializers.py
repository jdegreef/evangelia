from rest_framework import serializers

from .models import Article, Guide, Story, TestimonySubmission, Topic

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
    # The same topics by name, for the page's links: only those named in the
    # piece's own language, as the others have no page in it.
    topic_links = serializers.SerializerMethodField()

    class Meta:
        model = Article
        # Who reviewed it is shown to readers on articles and guides; on a
        # testimony `reviewed_by` is an editorial record and never sent.
        fields = [*ENTRY_DETAIL, "topic_links", "reviewed_by", "reviewed_at"]

    def get_topic_links(self, entry):
        found = [topic_json(t, entry.language) for t in entry.topics.all()]
        return [{"slug": t["slug"], "name": t["name"]} for t in found if t]


class GuideListSerializer(ArticleListSerializer):
    class Meta(ArticleListSerializer.Meta):
        model = Guide


class GuideSerializer(ArticleSerializer):
    class Meta(ArticleSerializer.Meta):
        model = Guide


STORY_LIST = [
    *ENTRY_LIST,
    "category",
    "background",
    "person_name",
    "protect_identity",
    "country",
    "place",
    "year",
    "verification",
    "image_url",
    "has_video",
    "has_audio",
    "featured_from",
]


class StoryListSerializer(serializers.ModelSerializer):
    has_video = serializers.SerializerMethodField()
    has_audio = serializers.SerializerMethodField()

    class Meta:
        model = Story
        fields = STORY_LIST

    def get_has_video(self, story):
        return bool(story.video_url)

    def get_has_audio(self, story):
        return bool(story.audio_url)


class StorySerializer(StoryListSerializer):
    topics = TopicRefField(many=True, read_only=True)

    class Meta:
        model = Story
        fields = [
            *ENTRY_DETAIL,
            *STORY_LIST,
            "before",
            "turning_point",
            "after",
            "key_verse",
            "video_url",
            "audio_url",
            "verification_note",
            "source",
            "source_url",
            "prayed_count",
            "encouraged_count",
        ]


class TestimonySubmissionSerializer(serializers.ModelSerializer):
    # A hidden form field people never fill in; bots often do.
    website = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = TestimonySubmission
        fields = [
            "name",
            "email",
            "phone",
            "country",
            "language",
            "category",
            "title",
            "before",
            "turning_point",
            "after",
            "story",
            "key_verse",
            "prefers_call",
            "media_url",
            "church",
            "consent_publish",
            "consent_contact",
            "anonymous",
            "at_risk",
            "website",
        ]
        extra_kwargs = {
            "story": {"max_length": 20000},
            "before": {"max_length": 8000},
            "turning_point": {"max_length": 8000},
            "after": {"max_length": 8000},
        }

    def validate_consent_publish(self, value):
        if not value:
            raise serializers.ValidationError("Consent is needed to send a story.")
        return value

    def validate(self, data):
        if data.get("consent_contact") and not (data.get("email") or data.get("phone")):
            raise serializers.ValidationError(
                {"email": "Give an email or phone so we can contact you."}
            )
        told = any(
            data.get(f, "").strip()
            for f in ("before", "turning_point", "after", "story")
        )
        # Someone who would rather talk needs only a line and a way to reach them.
        if not told and not data.get("prefers_call"):
            raise serializers.ValidationError(
                {"turning_point": "Tell us what happened, or ask for a call."}
            )
        if data.get("prefers_call") and not (data.get("email") or data.get("phone")):
            raise serializers.ValidationError(
                {"phone": "Give a phone or email so we can call you."}
            )
        return data

    def create(self, validated_data):
        validated_data.pop("website", None)
        return super().create(validated_data)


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
