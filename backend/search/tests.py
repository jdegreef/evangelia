from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from content.models import Article, Story, Topic, TopicTranslation
from learn.models import Course, Presentation, ReadingPlan
from scripture import lookup

from .engine import correct


def publish(model, **fields):
    defaults = {"body": "Text", "status": "published", "published_at": timezone.now()}
    return model.objects.create(**{**defaults, **fields})


class SearchApiTests(TestCase):
    def setUp(self):
        cache.clear()
        # Migrations publish the starter course, plans and deck; these tests
        # count on a site holding only the rows made here.
        for model in (Course, Presentation, ReadingPlan):
            model.objects.all().delete()
        self.client = APIClient()
        topic = Topic.objects.create(slug="resurrection")
        TopicTranslation.objects.create(
            topic=topic,
            language="en",
            name="Resurrection",
            question="Did Jesus rise from the dead?",
            summary="Why it matters so much.",
        )
        # A topic not yet introduced in a language is not listed there.
        TopicTranslation.objects.create(topic=topic, language="es", name="Resurrección")
        publish(
            Article,
            slug="empty-tomb",
            language="en",
            title="The empty tomb",
            summary="Why the tomb was empty on the third day.",
            body="The women found the tomb empty.",
        )
        publish(
            Article,
            slug="empty-tomb",
            language="es",
            title="La tumba vacía",
            body="Las mujeres encontraron la tumba vacía.",
        )
        publish(
            Story,
            slug="wales",
            language="en",
            title="Revival in Wales",
            body="In 1904 thousands came to faith; the tomb of sin was empty.",
            category="conversion",
            place="Wales",
        )
        Article.objects.create(
            slug="draft", language="en", title="Empty draft", body="tomb"
        )

    def search(self, q, language="en", **params):
        return self.client.get(
            "/api/search/", {"q": q, "language": language, **params}
        ).json()

    def test_finds_published_rows_in_the_language_title_first(self):
        found = self.search("tomb")["results"]
        self.assertEqual(
            [(r["kind"], r["path"]) for r in found],
            [
                ("articles", "/articles/empty-tomb/"),
                ("testimonies", "/testimonies/wales/"),
            ],
        )
        self.assertEqual(
            found[0]["summary"], "Why the tomb was empty on the third day."
        )
        self.assertEqual(found[1]["category"], "conversion")

    def test_no_other_language_and_no_drafts(self):
        found = self.search("tumba", language="es")["results"]
        self.assertEqual([r["title"] for r in found], ["La tumba vacía"])
        self.assertEqual(self.search("tumba")["results"], [])
        self.assertNotIn(
            "Empty draft", [r["title"] for r in self.search("empty")["results"]]
        )

    def test_topics_are_searched(self):
        found = self.search("rise dead")["results"]
        self.assertEqual(found[0]["path"], "/topics/resurrection/")
        self.assertEqual(found[0]["title"], "Did Jesus rise from the dead?")

    def test_share_resources_are_searched(self):
        from share.models import Resource

        Resource.objects.create(
            slug="romans-road",
            language="en",
            kind="presentation",
            title="The Romans Road",
            summary="Five verses from Romans.",
            status="published",
        )
        Resource.objects.create(
            slug="next-steps",
            language="en",
            kind="next_steps",
            title="Next steps",
            summary="Start with Romans.",
            status="published",
        )
        paths = [r["path"] for r in self.search("romans", kind="share")["results"]]
        self.assertEqual(sorted(paths), ["/next-steps/", "/share/romans-road/"])

    def test_a_misspelled_word_finds_the_nearest_spelling(self):
        found = self.search("revivel")
        self.assertEqual(found["corrected"], "revival")
        self.assertEqual([r["title"] for r in found["results"]], ["Revival in Wales"])

    def test_a_missing_accent_is_put_back(self):
        # Postgres's Spanish stemming may find it unaided; either way it is found.
        self.assertEqual(correct("vacia", "es"), "vacía")
        found = self.search("vacia", language="es")
        self.assertEqual([r["title"] for r in found["results"]], ["La tumba vacía"])

    def test_no_correction_when_found_or_when_nothing_is_close(self):
        self.assertIsNone(self.search("tomb")["corrected"])
        # A real word the site doesn't cover is not turned into another.
        self.assertIsNone(self.search("tithes")["corrected"])
        found = self.search("xylophone")
        self.assertIsNone(found["corrected"])
        self.assertEqual(found["results"], [])

    def test_kind_filter(self):
        found = self.search("tomb", kind="testimonies")["results"]
        self.assertEqual([r["kind"] for r in found], ["testimonies"])

    def test_empty_query_and_unknown_language(self):
        self.assertEqual(self.search("  ")["results"], [])
        self.assertEqual(
            self.client.get("/api/search/?q=x&language=xx").status_code, 404
        )

    def test_a_reference_finds_the_passage(self):
        passage = self.search("John 3:16")["scripture"]["passage"]
        self.assertEqual(passage["ref"], "JHN.3.16")
        self.assertTrue(passage["verses"][0]["text"])

    def test_words_find_verses(self):
        verses = self.search("love your enemies")["scripture"]["verses"]
        self.assertTrue(verses)
        self.assertIn("enemies", verses[0]["text"].lower())

    def test_one_word_shows_verses_only_when_the_site_has_nothing(self):
        self.assertEqual(self.search("tomb")["scripture"]["verses"], [])
        self.assertTrue(self.search("enemies")["scripture"]["verses"])

    def test_sitemap_lists_every_page_with_its_languages(self):
        pages = {
            p["path"]: p["languages"]
            for p in self.client.get("/api/search/sitemap/").json()["results"]
        }
        self.assertEqual(set(pages["/articles/empty-tomb/"]), {"en", "es"})
        self.assertEqual(set(pages["/testimonies/wales/"]), {"en"})
        self.assertEqual(set(pages["/topics/resurrection/"]), {"en"})
        self.assertNotIn("/articles/draft/", pages)

    def test_catalog_lists_titles_in_one_language(self):
        rows = self.client.get("/api/search/catalog/?language=en").json()["results"]
        by_path = {r["path"]: r for r in rows}
        self.assertEqual(by_path["/articles/empty-tomb/"]["title"], "The empty tomb")
        self.assertEqual(by_path["/articles/empty-tomb/"]["kind"], "articles")
        self.assertNotIn("/articles/draft/", by_path)
        self.assertEqual(
            self.client.get("/api/search/catalog/?language=xx").status_code, 404
        )


class ReferenceTests(TestCase):
    def test_spoken_references(self):
        cases = {
            "John 3:16": "JHN.3.16",
            "juan 3:16-18": "JHN.3.16-18",
            "João 3:16": "JHN.3.16",
            "1 coríntios 15": "1CO.15",
            "Cântico dos Cânticos 2:1": "SNG.2.1",
            "1 Corinthians 15": "1CO.15",
            "1 corintios 15:3": "1CO.15.3",
            "Génesis 1:1": "GEN.1.1",
            "genesis 1.1": "GEN.1.1",
            "Psalms 23": "PSA.23",
            "JHN.3.16": "JHN.3.16",
            "jhn.3.16": "JHN.3.16",
        }
        for text, ref in cases.items():
            with self.subTest(text):
                self.assertEqual(lookup.reference(text), ref)

    def test_not_references(self):
        for text in ["love", "is god real", "3:16", "Hezekiah 1:1"]:
            with self.subTest(text):
                self.assertIsNone(lookup.reference(text))
