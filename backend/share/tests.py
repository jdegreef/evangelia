from io import StringIO

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from scripture import bible

from . import seed
from .models import Resource, Section


class SeedFileTests(TestCase):
    """The files under share/seed/ are the site's first resources."""

    def setUp(self):
        self.seeds = seed.load_all()

    def test_every_seed_has_every_language(self):
        # A translation still to write must be listed in
        # editorial/translations_pending.txt (CLAUDE.md, "Languages").
        from editorial.translations import pending

        waiting = pending()
        by_language = {}
        for s in self.seeds:
            by_language.setdefault(s.language, set()).add(s.slug)
        self.assertEqual(set(by_language), set(settings.CONTENT_LANGUAGES))
        for language in settings.CONTENT_LANGUAGES:
            listed = {
                slug
                for slug in by_language["en"]
                if (language, f"share/seed/{language}/{slug}.md") in waiting
            }
            self.assertEqual(
                by_language[language] | listed, by_language["en"], language
            )

    def test_every_reference_reads_in_its_language(self):
        for s in self.seeds:
            refs = [r for x in s.sections for r in x.refs] + [s.card_ref]
            for ref in refs:
                with self.subTest(seed=f"{s.language}/{s.slug}", ref=ref):
                    self.assertTrue(bible.passage(ref, s.language)["verses"])

    def test_every_seed_is_complete(self):
        kinds = set(Resource.Kind.values)
        for s in self.seeds:
            with self.subTest(seed=f"{s.language}/{s.slug}"):
                self.assertIn(s.kind, kinds)
                self.assertTrue(s.summary and s.share_text and s.card_ref)
                self.assertGreaterEqual(len(s.sections), 3)
                self.assertTrue(all(x.refs for x in s.sections))

    def test_spanish_links_stay_in_spanish(self):
        for s in self.seeds:
            if s.language == "es":
                text = s.intro + s.closing + "".join(x.body for x in s.sections)
                self.assertNotIn("](/share", text, s.slug)
                self.assertNotIn("](/next-steps", text, s.slug)
                self.assertNotIn("](/testimonies", text, s.slug)

    def test_parse(self):
        found = seed.parse(
            "---\nkind: presentation\ntitle: T\norder: 2\n---\nHello.\n\n"
            "## One\nrefs: JHN.3.16, ROM.5.8\nBody one.\n\n## Two\nBody two.\n\n"
            "## Closing\nBye.\n",
            "t",
            "en",
        )
        self.assertEqual(found.intro, "Hello.")
        self.assertEqual(found.order, 2)
        self.assertEqual(
            [(x.heading, x.body, x.refs) for x in found.sections],
            [("One", "Body one.", ["JHN.3.16", "ROM.5.8"]), ("Two", "Body two.", [])],
        )
        self.assertEqual(found.closing, "Bye.")


class LoadSeedTests(TestCase):
    def load(self, *args):
        call_command("load_share_seed", *args, stdout=StringIO())

    def test_creates_every_seed_once_and_keeps_edits(self):
        self.load()
        count = Resource.objects.count()
        self.assertEqual(count, len(seed.load_all()))
        row = Resource.objects.get(slug="romans-road", language="en")
        row.title = "Edited"
        row.save()
        self.load()
        self.assertEqual(Resource.objects.count(), count)
        self.assertEqual(Resource.objects.get(pk=row.pk).title, "Edited")

    def test_update_overwrites_from_the_files(self):
        self.load()
        Resource.objects.filter(slug="romans-road").update(title="Edited")
        self.load("--update")
        row = Resource.objects.get(slug="romans-road", language="en")
        self.assertEqual(row.title, "The Romans Road")
        self.assertEqual(row.sections.count(), 5)


class ShareApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.en = Resource.objects.create(
            slug="romans-road",
            language="en",
            kind="presentation",
            title="The Romans Road",
            card_ref="ROM.6.23",
            status="published",
        )
        Section.objects.create(
            resource=self.en, order=0, heading="All", body="b", refs=["ROM.3.23"]
        )
        Resource.objects.create(
            slug="romans-road",
            language="es",
            kind="presentation",
            title="El camino de Romanos",
            status="published",
        )
        Resource.objects.create(
            slug="next-steps",
            language="en",
            kind="next_steps",
            title="Next steps",
            status="published",
        )
        Resource.objects.create(
            slug="draft", language="en", kind="conversation", title="Draft"
        )

    def test_lists_published_rows_in_the_language(self):
        en = self.client.get("/api/share/?language=en").json()["results"]
        self.assertEqual({r["slug"] for r in en}, {"romans-road", "next-steps"})
        es = self.client.get("/api/share/?language=es").json()["results"]
        self.assertEqual([r["title"] for r in es], ["El camino de Romanos"])

    def test_filters_by_kind(self):
        rows = self.client.get("/api/share/?language=en&kind=next_steps").json()
        self.assertEqual([r["slug"] for r in rows["results"]], ["next-steps"])

    def test_detail_carries_sections_with_their_verses(self):
        data = self.client.get("/api/share/romans-road/?language=en").json()
        self.assertEqual(data["languages"], ["en", "es"])
        self.assertEqual(data["card"]["ref"], "ROM.6.23")
        self.assertTrue(data["card"]["verses"][0]["text"])
        [section] = data["sections"]
        self.assertEqual(section["heading"], "All")
        self.assertEqual(section["passages"][0]["ref"], "ROM.3.23")

    def test_no_english_fallback_and_no_drafts(self):
        self.assertEqual(
            self.client.get("/api/share/next-steps/?language=es").status_code, 404
        )
        self.assertEqual(
            self.client.get("/api/share/draft/?language=en").status_code, 404
        )

    def test_unknown_language_is_404(self):
        self.assertEqual(self.client.get("/api/share/?language=xx").status_code, 404)
