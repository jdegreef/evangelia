from django.conf import settings
from django.test import SimpleTestCase
from rest_framework.test import APIClient

from . import bible


class BibleTests(SimpleTestCase):
    def test_every_content_language_has_its_bible(self):
        self.assertEqual(bible.languages(), ["en", "es", "pt"])
        self.assertEqual(sorted(settings.CONTENT_LANGUAGES), bible.languages())
        for language in ("en", "es", "pt"):
            meta = bible.edition(language)["meta"]
            self.assertEqual(
                meta["licence"], "CC0 1.0 Universal (public domain dedication)"
            )

    def test_a_verse_range(self):
        data = bible.passage("JHN.3.16-17")
        self.assertEqual([v["verse"] for v in data["verses"]], [16, 17])
        self.assertIn("world", data["verses"][0]["text"])

    def test_portuguese(self):
        data = bible.passage("JHN.3.16", "pt")
        self.assertIn("mundo", data["verses"][0]["text"])

    def test_a_whole_chapter_stops_at_its_end(self):
        data = bible.passage("PSA.23")
        self.assertEqual(data["verses"][-1]["verse"], 6)

    def test_bad_references(self):
        for ref in ("XYZ.1.1", "JHN", "JHN.3.18-16", "JHN.999.1", "JHN.3.16;"):
            with self.assertRaises(bible.BadReference, msg=ref):
                bible.passage(ref)


class PassageApiTests(SimpleTestCase):
    databases = {"default"}

    def test_passage_endpoint(self):
        client = APIClient()
        response = client.get("/api/scripture/passage/?ref=ROM.10.9&language=es")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["edition"]["edition"], "owb-es-b")
        self.assertEqual(
            client.get("/api/scripture/passage/?ref=nope").status_code, 400
        )
        self.assertEqual(
            client.get("/api/scripture/passage/?ref=ROM.10.9&language=xx").status_code,
            404,
        )
