import re
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from . import library
from .models import Question, Study, Term

QUESTION = """---
title: Did Jesus rise?
summary: Yes.
category: jesus
order: 2
passages: 1CO.15.3-8, LUK.24.1-12
related: did-jesus-exist
---
The short answer.

<!-- essay -->

The essay.
"""

GLOSSARY = """Preamble.

## Grace {#grace}
related: good-enough
God's undeserved kindness.

## Faith {#faith}
passages: HEB.11.1
Trust in God.
"""


class LibraryTests(TestCase):
    def test_reads_a_question(self):
        meta, body = library.parse_file(QUESTION, "x")
        self.assertEqual(meta["passages"], ["1CO.15.3-8", "LUK.24.1-12"])
        self.assertEqual(meta["order"], 2)
        self.assertIn("<!-- essay -->", body)

    def test_reads_the_glossary(self):
        grace, faith = library.parse_glossary(GLOSSARY, "en", "x")
        self.assertEqual((grace.slug, grace.fields["title"]), ("grace", "Grace"))
        self.assertEqual(grace.fields["related"], ["good-enough"])
        self.assertEqual(grace.fields["body"], "God's undeserved kindness.")
        self.assertEqual(faith.fields["passages"], ["HEB.11.1"])

    def test_bundled_library_parses_and_pairs_up(self):
        items = library.read()
        by_lang = {}
        for item in items:
            by_lang.setdefault(item.language, set()).add((item.model, item.slug))
        self.assertTrue(by_lang["en"])
        # Every English piece has its Spanish version, and the other way round.
        self.assertEqual(by_lang["en"], by_lang["es"])
        questions = {i.slug for i in items if i.model == "question"}
        for item in items:
            for slug in item.fields.get("related", []):
                self.assertIn(slug, questions, f"{item.slug} relates to {slug}")

    def test_bundled_text_fits_its_fields(self):
        # SQLite ignores max_length but Postgres does not.
        limits = {
            f.name: f.max_length
            for model in (Question, Study, Term)
            for f in model._meta.fields
            if getattr(f, "max_length", None)
        }
        for item in library.read():
            for name, value in item.fields.items():
                if isinstance(value, str) and name in limits:
                    self.assertLessEqual(
                        len(value),
                        limits[name],
                        f"{item.language}/{item.slug}: {name} is too long",
                    )

    def test_links_inside_the_library_lead_somewhere(self):
        items = library.read()
        pages = {f"/questions/{i.slug}/" for i in items if i.model == "question"}
        sections = {"path": "/why-i-believe/", "compare": "/compare/"}
        for i in items:
            if i.model == "study":
                prefix = sections.get(i.fields["section"], "/evidence/")
                pages |= {f"{prefix}{i.slug}/", prefix}
        pages |= {"/questions/", "/testimonies/", "/glossary/", "/plans/", "/courses/"}
        # Articles, guides and share resources that exist in English.
        backend = Path(__file__).resolve().parent.parent
        for root, prefix in (
            ("content/seed/articles/en", "/articles/"),
            ("content/seed/guides/en", "/guides/"),
            ("share/seed/en", "/share/"),
        ):
            pages |= {f"{prefix}{p.stem}/" for p in (backend / root).glob("*.md")}
        for item in items:
            text = item.fields.get("body", "") + item.fields.get("short_answer", "")
            for href in re.findall(r"\]\((/[^)]*)\)", text):
                self.assertIn(
                    href, pages, f"{item.language}/{item.slug} links to {href}"
                )


class LoaderTests(TestCase):
    def load(self, root, *args):
        out = StringIO()
        original = library.ROOT
        library.ROOT = root
        try:
            call_command("load_apologetics", *args, stdout=out)
        finally:
            library.ROOT = original
        return out.getvalue()

    def write(self, root, text):
        path = Path(root) / "en" / "questions" / "did-jesus-rise.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def test_creates_then_updates_then_keeps_admin_edits(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            self.write(root, QUESTION)
            self.assertIn("1 created", self.load(root))
            q = Question.objects.get(slug="did-jesus-rise", language="en")
            self.assertEqual(q.status, "published")
            self.assertEqual(q.short_answer, "The short answer.")
            self.assertEqual(q.body, "The essay.")

            self.assertIn("1 unchanged", self.load(root))
            self.write(root, QUESTION.replace("The essay.", "A better essay."))
            self.assertIn("1 updated", self.load(root))

            q.refresh_from_db()
            q.title = "Edited by an editor"
            q.save()
            self.write(root, QUESTION.replace("The essay.", "Third version."))
            self.assertIn("1 kept", self.load(root))
            q.refresh_from_db()
            self.assertEqual(q.title, "Edited by an editor")
            self.assertIn("1 updated", self.load(root, "--force"))

    def test_bundled_library_loads(self):
        call_command("load_apologetics", stdout=StringIO())
        self.assertTrue(Question.objects.filter(language="es").exists())
        self.assertTrue(Study.objects.filter(section="path").exists())
        self.assertTrue(Term.objects.exists())


def make(model, **fields):
    defaults = {"language": "en", "status": "published", "body": "Body"}
    return model.objects.create(**{**defaults, **fields})


class ApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        make(
            Question,
            slug="did-jesus-rise",
            title="Did Jesus rise?",
            category="jesus",
            short_answer="Yes.",
            related=["did-jesus-exist", "missing"],
        )
        make(
            Question,
            slug="did-jesus-exist",
            title="Did Jesus exist?",
            category="jesus",
            short_answer="Yes.",
        )
        make(
            Question,
            slug="did-jesus-rise",
            language="es",
            title="¿Resucitó Jesús?",
            category="jesus",
            short_answer="Sí.",
        )
        make(
            Question,
            slug="draft",
            title="Draft",
            category="god",
            short_answer="x",
            status="draft",
        )
        for order, slug in enumerate(["god", "jesus", "gospel"]):
            make(Study, slug=slug, title=slug.title(), section="path", order=order)
        make(Study, slug="islam", title="Islam", section="compare")
        make(Term, slug="grace", title="Grace", related=["did-jesus-rise"])

    def get(self, path):
        return self.client.get(f"/api/apologetics/{path}")

    def test_lists_published_questions_in_the_language(self):
        en = self.get("questions/?language=en").json()["results"]
        self.assertEqual(
            sorted(q["slug"] for q in en), ["did-jesus-exist", "did-jesus-rise"]
        )
        es = self.get("questions/?language=es").json()["results"]
        self.assertEqual([q["title"] for q in es], ["¿Resucitó Jesús?"])

    def test_question_detail(self):
        data = self.get("questions/did-jesus-rise/?language=en").json()
        self.assertEqual(data["short_answer"], "Yes.")
        self.assertEqual(data["languages"], ["en", "es"])
        self.assertEqual([r["slug"] for r in data["related"]], ["did-jesus-exist"])
        self.assertEqual(data["video_url"], "")

    def test_loading_keeps_a_video_set_in_the_admin(self):
        url = "https://www.youtube.com/watch?v=abcdefghijk"
        call_command("load_apologetics", stdout=StringIO())
        Question.objects.filter(language="en").update(video_url=url)
        call_command("load_apologetics", "--force", stdout=StringIO())
        q = Question.objects.get(slug="did-jesus-rise", language="en")
        self.assertEqual(q.video_url, url)

    def test_no_english_fallback_and_no_drafts(self):
        self.assertEqual(
            self.get("questions/did-jesus-exist/?language=es").status_code, 404
        )
        self.assertEqual(self.get("questions/draft/?language=en").status_code, 404)

    def test_studies_by_section_with_neighbours(self):
        path = self.get("studies/?section=path&language=en").json()["results"]
        self.assertEqual([s["slug"] for s in path], ["god", "jesus", "gospel"])
        data = self.get("studies/jesus/?language=en").json()
        self.assertEqual(data["previous"]["slug"], "god")
        self.assertEqual(data["next"]["slug"], "gospel")
        self.assertIsNone(self.get("studies/islam/?language=en").json()["next"])

    def test_glossary(self):
        (grace,) = self.get("glossary/?language=en").json()["results"]
        self.assertEqual(
            grace["related"], [{"slug": "did-jesus-rise", "title": "Did Jesus rise?"}]
        )


class AskTests(TestCase):
    def setUp(self):
        from django.core.cache import cache

        cache.clear()
        self.client = APIClient()

    def post(self, **over):
        body = {
            "question": "If God is good, why did my mother die so young?",
            "language": "en",
            "may_publish": True,
            **over,
        }
        return self.client.post("/api/apologetics/ask/", body, format="json")

    def test_keeps_question_privately(self):
        from .models import ReaderQuestion

        self.assertEqual(self.post(email="r@example.com").status_code, 201)
        rq = ReaderQuestion.objects.get()
        self.assertEqual(rq.status, "new")
        self.assertEqual(rq.email, "r@example.com")

    def test_refuses_bad_input_and_ignores_bots(self):
        from .models import ReaderQuestion

        self.assertEqual(self.post(question="why").status_code, 400)
        self.assertEqual(self.post(language="xx").status_code, 400)
        self.assertEqual(self.post(website="spam").status_code, 201)
        self.assertFalse(ReaderQuestion.objects.exists())


class ReaderQuestionAdminTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model

        from .models import ReaderQuestion

        self.admin = get_user_model().objects.create_superuser("ed", "ed@example.com")
        self.client.force_login(self.admin)
        self.rq = ReaderQuestion.objects.create(
            question="Can I trust the Gospels?", email="r@example.com", language="es"
        )

    def act(self, action):
        return self.client.post(
            "/admin/apologetics/readerquestion/",
            {"action": action, "_selected_action": [self.rq.pk]},
        )

    def test_start_answer_then_email_once_published(self):
        from django.core import mail

        self.act("start_answer")
        self.rq.refresh_from_db()
        draft = Question.objects.get(slug=self.rq.answer_slug, language="es")
        self.assertTrue(draft.from_reader)
        self.assertEqual(draft.status, "draft")
        self.assertEqual(self.rq.status, "answering")

        self.act("email_answer")
        self.assertEqual(len(mail.outbox), 0)  # not published yet

        draft.status = "published"
        draft.save()
        self.act("email_answer")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(f"/es/questions/{draft.slug}/", mail.outbox[0].body)
        self.rq.refresh_from_db()
        self.assertEqual(self.rq.status, "answered")
        self.act("email_answer")
        self.assertEqual(len(mail.outbox), 1)  # never twice

    def test_reserved_slug(self):
        from django.core.exceptions import ValidationError

        q = Question(
            slug="ask", language="en", title="Ask", category="god", short_answer="x"
        )
        with self.assertRaises(ValidationError):
            q.full_clean()
