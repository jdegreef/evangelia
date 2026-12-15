from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Article, Story, Topic, TopicTranslation


def publish(model, **fields):
    defaults = {"body": "Text", "status": "published", "published_at": timezone.now()}
    return model.objects.create(**{**defaults, **fields})


class ContentApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.topic = Topic.objects.create(slug="resurrection")
        TopicTranslation.objects.create(
            topic=self.topic,
            language="en",
            name="Resurrection",
            question="Did Jesus rise from the dead?",
        )
        TopicTranslation.objects.create(
            topic=self.topic, language="es", name="Resurrección"
        )
        self.en = publish(
            Article, slug="empty-tomb", language="en", title="The empty tomb"
        )
        self.es = publish(
            Article, slug="empty-tomb", language="es", title="La tumba vacía"
        )
        self.en.topics.add(self.topic)
        Article.objects.create(slug="draft", language="en", title="Draft", body="x")

    def test_lists_only_published_rows_in_the_asked_language(self):
        en = self.client.get("/api/content/articles/?language=en").json()["results"]
        es = self.client.get("/api/content/articles/?language=es").json()["results"]
        self.assertEqual([a["title"] for a in en], ["The empty tomb"])
        self.assertEqual([a["title"] for a in es], ["La tumba vacía"])

    def test_no_english_fallback(self):
        publish(Article, slug="only-english", language="en", title="Only English")
        self.assertEqual(
            self.client.get(
                "/api/content/articles/only-english/?language=es"
            ).status_code,
            404,
        )

    def test_unknown_language_is_404(self):
        self.assertEqual(
            self.client.get("/api/content/articles/?language=xx").status_code, 404
        )

    def test_detail_carries_topics_and_body(self):
        data = self.client.get("/api/content/articles/empty-tomb/?language=en").json()
        self.assertEqual(data["topics"], ["resurrection"])
        self.assertEqual(data["body"], "Text")
        self.assertEqual(data["languages"], ["en", "es"])

    def test_topic_page_gathers_every_kind(self):
        story = publish(
            Story, slug="wales", language="en", title="Wales 1904", theme="conversion"
        )
        story.topics.add(self.topic)
        data = self.client.get("/api/content/topics/resurrection/?language=en").json()
        self.assertEqual(data["question"], "Did Jesus rise from the dead?")
        self.assertEqual([a["slug"] for a in data["articles"]], ["empty-tomb"])
        self.assertEqual([s["slug"] for s in data["stories"]], ["wales"])
        self.assertEqual(data["guides"], [])
        self.assertEqual(data["languages"], ["en", "es"])

    def test_stories_filter_by_theme(self):
        publish(Story, slug="a", language="en", title="A", theme="prayer")
        publish(Story, slug="b", language="en", title="B", theme="miracle")
        found = self.client.get(
            "/api/content/stories/?language=en&theme=prayer"
        ).json()["results"]
        self.assertEqual([s["slug"] for s in found], ["a"])
