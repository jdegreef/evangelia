from datetime import timedelta
from unittest.mock import patch

from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from content.management.commands.load_testimony_drafts import approvals

from .models import (
    Article,
    Guide,
    Story,
    TestimonyCollection,
    TestimonyCollectionTranslation,
    TestimonySubmission,
    Topic,
    TopicTranslation,
)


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

    def test_detail_names_its_topics_in_its_own_language(self):
        self.es.topics.add(self.topic, Topic.objects.create(slug="unnamed"))
        data = self.client.get("/api/content/articles/empty-tomb/?language=es").json()
        self.assertEqual(
            data["topic_links"], [{"slug": "resurrection", "name": "Resurrección"}]
        )

    def test_topic_page_gathers_every_kind(self):
        story = publish(
            Story,
            slug="wales",
            language="en",
            title="Wales 1904",
            category="conversion",
        )
        story.topics.add(self.topic)
        data = self.client.get("/api/content/topics/resurrection/?language=en").json()
        self.assertEqual(data["question"], "Did Jesus rise from the dead?")
        self.assertEqual([a["slug"] for a in data["articles"]], ["empty-tomb"])
        self.assertEqual([s["slug"] for s in data["testimonies"]], ["wales"])
        self.assertEqual(data["guides"], [])
        self.assertEqual(data["languages"], ["en", "es"])


class TestimonyApiTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.topic = Topic.objects.create(slug="deity-of-christ")
        self.a = publish(
            Story,
            slug="a",
            language="en",
            title="A",
            category="conversion",
            background="muslim",
            country="EG",
            year=1995,
            video_url="https://youtu.be/x",
            editor_notes="private",
        )
        self.b = publish(
            Story, slug="b", language="en", title="B", category="miracle", year=2012
        )
        self.c = publish(
            Story, slug="c", language="en", title="C", category="conversion"
        )
        self.a.topics.add(self.topic)
        self.article = publish(
            Article, slug="is-jesus-god", language="en", title="Is Jesus God?"
        )
        self.article.topics.add(self.topic)

    def slugs(self, query):
        found = self.client.get(f"/api/content/testimonies/?language=en&{query}")
        return sorted(t["slug"] for t in found.json()["results"])

    def test_filters(self):
        self.assertEqual(self.slugs("category=conversion"), ["a", "c"])
        self.assertEqual(self.slugs("background=muslim"), ["a"])
        self.assertEqual(self.slugs("country=EG"), ["a"])
        self.assertEqual(self.slugs("decade=1990"), ["a"])
        self.assertEqual(self.slugs("decade=2010"), ["b"])
        self.assertEqual(self.slugs("media=video"), ["a"])
        self.assertEqual(self.slugs("media=written"), ["b", "c"])

    def test_detail_hides_editorial_fields_and_brings_related(self):
        data = self.client.get("/api/content/testimonies/a/?language=en").json()
        self.assertNotIn("editor_notes", data)
        self.assertNotIn("consent_on_file", data)
        self.assertNotIn("reviewed_by", data)
        self.assertTrue(data["has_video"])
        self.assertEqual([r["slug"] for r in data["related"]], ["c", "b"])
        self.assertEqual(
            [r["slug"] for r in data["related_articles"]], ["is-jesus-god"]
        )

    def test_article_says_who_reviewed_it(self):
        Article.objects.filter(pk=self.article.pk).update(reviewed_by="Ana Ruiz")
        data = self.client.get("/api/content/articles/is-jesus-god/?language=en").json()
        self.assertEqual(data["reviewed_by"], "Ana Ruiz")

    def test_article_brings_further_reading(self):
        other = publish(Article, slug="trinity", language="en", title="The Trinity")
        other.topics.add(self.topic)
        publish(Article, slug="unrelated", language="en", title="Unrelated")
        data = self.client.get("/api/content/articles/is-jesus-god/?language=en").json()
        # Same topic first, then the newest of its kind, never itself.
        self.assertEqual(
            [r["slug"] for r in data["related_articles"]], ["trinity", "unrelated"]
        )
        self.assertEqual(data["related_guides"], [])

    def test_featured_is_newest_feature_date_not_in_the_future(self):
        today = timezone.localdate()
        Story.objects.filter(pk=self.b.pk).update(featured_from=today - timedelta(7))
        Story.objects.filter(pk=self.c.pk).update(featured_from=today + timedelta(7))
        data = self.client.get("/api/content/testimonies/featured/?language=en").json()
        self.assertEqual(data["slug"], "b")

    def test_responses_count_and_reject_unknown(self):
        url = "/api/content/testimonies/a/responses/?language=en"
        self.client.post(url, {"response": "prayed"}, format="json")
        data = self.client.post(url, {"response": "prayed"}, format="json").json()
        self.assertEqual(data, {"prayed": 2, "encouraged": 0})
        bad = self.client.post(url, {"response": "x"}, format="json")
        self.assertEqual(bad.status_code, 400)
        missing = "/api/content/testimonies/nope/responses/?language=en"
        self.assertEqual(
            self.client.post(
                missing, {"response": "prayed"}, format="json"
            ).status_code,
            404,
        )

    def test_collection_lists_published_rows_in_order(self):
        collection = TestimonyCollection.objects.create(
            slug="from-islam", story_slugs=["c", "missing", "a"]
        )
        TestimonyCollectionTranslation.objects.create(
            collection=collection, language="en", title="From Islam to Christ"
        )
        data = self.client.get(
            "/api/content/testimony-collections/from-islam/?language=en"
        ).json()
        self.assertEqual([t["slug"] for t in data["testimonies"]], ["c", "a"])
        listed = self.client.get("/api/content/testimony-collections/?language=es")
        self.assertEqual(listed.json()["results"], [])

    def test_submission_needs_consent_and_drops_bots(self):
        url = "/api/content/testimonies/submit/"
        story = {"name": "Ana", "story": "God answered.", "language": "es"}
        self.assertEqual(
            self.client.post(url, {**story, "consent_publish": False}).status_code, 400
        )
        self.assertEqual(
            self.client.post(url, {**story, "consent_publish": True}).status_code, 201
        )
        self.client.post(url, {**story, "consent_publish": True, "website": "spam"})
        self.assertEqual(TestimonySubmission.objects.count(), 1)

    def test_submission_in_three_parts_or_a_call(self):
        url = "/api/content/testimonies/submit/"
        base = {"name": "Ana", "language": "es", "consent_publish": True}
        self.assertEqual(self.client.post(url, base).status_code, 400)
        three = {
            **base,
            "before": "Lost.",
            "turning_point": "Met Christ.",
            "after": "Free.",
        }
        self.assertEqual(self.client.post(url, three).status_code, 201)
        call = {**base, "prefers_call": True}
        self.assertEqual(self.client.post(url, call).status_code, 400)
        call["phone"] = "+506 8888 0000"
        call["consent_contact"] = True
        self.assertEqual(self.client.post(url, call).status_code, 201)
        sub = TestimonySubmission.objects.get(turning_point="Met Christ.")
        self.assertEqual(sub.after, "Free.")

    def test_publishing_needs_source_consent_and_a_valid_verse(self):
        story = Story(
            slug="d", title="D", category="prayer", body="x", status="published"
        )
        with self.assertRaises(ValidationError) as caught:
            story.full_clean()
        self.assertIn("source", caught.exception.message_dict)
        self.assertIn("consent_on_file", caught.exception.message_dict)
        story.source, story.consent_on_file, story.key_verse = "Interview", True, "XYZ"
        with self.assertRaises(ValidationError) as caught:
            story.full_clean()
        self.assertEqual(list(caught.exception.message_dict), ["key_verse"])
        story.key_verse = "2CO.5.17"
        story.full_clean()
        story.slug = "share"
        with self.assertRaises(ValidationError):
            story.full_clean()


class TestimonyDraftTests(TestCase):
    def setUp(self):
        # Independent of what approved.toml lists today.
        patcher = patch(
            "content.management.commands.load_testimony_drafts.approvals",
            return_value={},
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_approved_file_names_bundled_testimonies_and_reviewers(self):
        approvals()  # raises CommandError on a bad entry

    def test_loads_every_bundled_draft_once_as_a_draft(self):
        from io import StringIO

        from django.core.management import call_command

        call_command("load_testimony_drafts", stdout=StringIO())
        drafts = Story.objects.all()
        self.assertEqual(drafts.count(), 20)
        self.assertFalse(drafts.exclude(status="draft").exists())
        self.assertFalse(drafts.filter(source="").exists())
        en = set(drafts.filter(language="en").values_list("slug", flat=True))
        es = set(drafts.filter(language="es").values_list("slug", flat=True))
        self.assertEqual(en, es)

        row = drafts.get(slug="spurgeon-look-and-live", language="es")
        row.title = "Edited"
        row.save()
        call_command("load_testimony_drafts", stdout=StringIO())
        self.assertEqual(Story.objects.count(), 20)
        row.refresh_from_db()
        self.assertEqual(row.title, "Edited")

    def test_publishes_only_approved_slugs_and_only_once(self):
        from datetime import date
        from io import StringIO

        from django.core.management import call_command

        module = "content.management.commands.load_testimony_drafts.approvals"

        def load(approved):
            with patch(module, return_value=approved):
                call_command("load_testimony_drafts", stdout=StringIO())

        slug = "spurgeon-look-and-live"
        review = {"reviewed_by": "Ana", "reviewed_at": date(2027, 1, 1)}
        load({})
        Story.objects.filter(slug=slug).update(title="Old text")
        load({slug: review})
        published = Story.objects.filter(status="published")
        self.assertEqual({s.slug for s in published}, {slug})
        self.assertEqual(published.count(), 2)
        for story in published:
            self.assertEqual(story.reviewed_by, "Ana")
            self.assertIsNotNone(story.published_at)
            self.assertNotEqual(story.title, "Old text")

        published.update(status="draft")  # an editor takes it down
        load({slug: review})
        self.assertFalse(Story.objects.filter(status="published").exists())

    def test_drafts_can_be_published_as_published_records(self):
        from io import StringIO

        from django.core.management import call_command

        call_command("load_testimony_drafts", stdout=StringIO())
        for story in Story.objects.all():
            story.status = "published"
            story.full_clean()  # source given, verification "published": no consent needed


class ContentSeedTests(TestCase):
    def test_reads_quoted_front_matter_without_its_quotes(self):
        from content.management.commands.load_content_seed import parse

        fields = parse(
            '---\ntitle: "John 14:6 explained: \\"I am the way\\""\n'
            'summary: "I\'m scared": answered\n---\nBody\n',
            "x.md",
        )
        self.assertEqual(fields["title"], 'John 14:6 explained: "I am the way"')
        self.assertEqual(fields["summary"], '"I\'m scared": answered')

    def test_no_seed_title_keeps_its_quotes(self):
        from content.management.commands.load_content_seed import read

        for _, slug, language, fields in read():
            self.assertFalse(
                fields["title"].startswith('"') and fields["title"].endswith('"'),
                f"{language}/{slug}",
            )

    def test_loads_bundled_articles_and_guides_published_once(self):
        from io import StringIO

        from django.core.management import call_command

        from content.management.commands.load_content_seed import read

        seeds = read()
        self.assertTrue(seeds)
        call_command("load_content_seed", stdout=StringIO())
        total = Article.objects.count() + Guide.objects.count()
        self.assertEqual(total, len(seeds))
        self.assertFalse(Article.objects.exclude(status="published").exists())
        self.assertFalse(Guide.objects.exclude(status="published").exists())
        self.assertFalse(
            Guide.objects.filter(language="en").exclude(source_type="original").exists()
        )
        self.assertFalse(
            Guide.objects.exclude(language="en")
            .exclude(source_type="ai_translation")
            .exists()
        )
        # Every language has the same slugs (no English fallback on the site).
        for model in (Article, Guide):
            en = set(model.objects.filter(language="en").values_list("slug", flat=True))
            for lang in ("es", "pt"):
                other = set(
                    model.objects.filter(language=lang).values_list("slug", flat=True)
                )
                self.assertEqual(en, other, f"{model.__name__} {lang}")

        row = Guide.objects.first()
        row.title = "Edited"
        row.save()
        call_command("load_content_seed", stdout=StringIO())
        self.assertEqual(Article.objects.count() + Guide.objects.count(), total)
        row.refresh_from_db()
        self.assertEqual(row.title, "Edited")


class TopicSeedTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from io import StringIO

        from django.core.management import call_command

        for command, kwargs in [
            ("load_share_seed", {}),
            ("load_learning_seed", {"publish": True}),
            ("load_apologetics", {}),
            ("load_content_seed", {}),
            ("load_topics", {}),
        ]:
            call_command(command, stdout=StringIO(), **kwargs)

    def test_every_topic_is_named_in_every_language_and_tags_real_pieces(self):
        from django.conf import settings

        from content.management.commands.load_topics import KINDS, read

        for spec in read():
            self.assertEqual(
                set(spec["names"]), set(settings.CONTENT_LANGUAGES), spec["slug"]
            )
            for kind, model in KINDS.items():
                for slug in spec.get(kind, []):
                    self.assertTrue(
                        model.objects.filter(slug=slug, language="en").exists(),
                        f"{spec['slug']}: no {kind} {slug}",
                    )

    def test_tags_only_untagged_pieces(self):
        from io import StringIO

        from django.core.management import call_command

        from apologetics.models import Question

        q = Question.objects.get(slug="did-jesus-rise", language="en")
        self.assertEqual([t.slug for t in q.topics.all()], ["resurrection"])
        q.topics.set([Topic.objects.get(slug="the-bible")])
        call_command("load_topics", stdout=StringIO())
        self.assertEqual([t.slug for t in q.topics.all()], ["the-bible"])

    def test_topic_page_lists_questions_courses_and_plans(self):
        data = self.client.get("/api/content/topics/resurrection/?language=es").json()
        self.assertEqual(data["name"], "La resurrección")
        self.assertIn("did-jesus-rise", [q["slug"] for q in data["questions"]])
        self.assertEqual([c["slug"] for c in data["courses"]], ["the-resurrection"])
        self.assertIn("holy-week", [p["slug"] for p in data["plans"]])

    def test_question_links_to_its_lesson_courses_and_verses(self):
        links = self.client.get(
            "/api/apologetics/questions/anxiety/?language=en"
        ).json()["links"]
        self.assertEqual([t["slug"] for t in links["topics"]], ["suffering"])
        self.assertIn(
            "where-is-god-in-suffering", [c["slug"] for c in links["courses"]]
        )
        self.assertEqual(links["verses"]["slug"], "anxiety")
        fine = self.client.get(
            "/api/apologetics/questions/fine-tuning/?language=en"
        ).json()["links"]
        self.assertEqual(fine["lesson"]["course"]["slug"], "is-there-a-god")

    def test_lesson_links_to_the_question_on_the_same_thing(self):
        data = self.client.get(
            "/api/learn/courses/is-there-a-god/lessons/fine-tuning/?language=en"
        ).json()
        self.assertEqual(data["question"]["slug"], "fine-tuning")
