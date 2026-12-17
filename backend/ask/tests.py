from decimal import Decimal
from types import SimpleNamespace
from unittest import mock

from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apologetics.models import Question, Status

from . import assistant, retrieval
from .models import AskedQuestion

ON = {"ANTHROPIC_API_KEY": "test-key"}


def question(slug, title, body, language="en", **fields):
    return Question.objects.create(
        slug=slug,
        language=language,
        title=title,
        summary=fields.pop("summary", ""),
        short_answer=fields.pop("short_answer", ""),
        body=body,
        category="suffering",
        status=Status.PUBLISHED,
        **fields,
    )


def reply(*blocks, stop_reason="end_turn", input_tokens=5000, output_tokens=500):
    return SimpleNamespace(
        content=list(blocks),
        stop_reason=stop_reason,
        model="claude-opus-5-5",
        usage=SimpleNamespace(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=None,
        ),
    )


def text(value, *cited):
    return SimpleNamespace(
        type="text",
        text=value,
        citations=[
            SimpleNamespace(type="search_result_location", search_result_index=i)
            for i in cited
        ]
        or None,
    )


class RetrievalTests(TestCase):
    def setUp(self):
        question(
            "why-evil",
            "Why does God allow evil?",
            "God gives real freedom.\n\nSee [Romans 8:28](owb:ROM.8.28).",
        )
        question("did-jesus-rise", "Did Jesus rise?", "The tomb was empty.")
        question("por-que-mal", "¿Por qué Dios permite el mal?", "Libertad.", "es")

    def test_any_word_of_a_question_finds_a_source(self):
        sources = retrieval.content_sources(
            "Why would a good God allow suffering?", "en"
        )
        paths = [s.path for s in sources]
        self.assertIn("/questions/why-evil/", paths)
        self.assertNotIn("/questions/did-jesus-rise/", paths)

    def test_only_the_readers_language(self):
        sources = retrieval.content_sources("Wickedness hurts", "es")
        self.assertEqual([s.path for s in sources], [])
        sources = retrieval.content_sources("Dios permite el mal", "es")
        self.assertEqual(sources[0].path, "/questions/por-que-mal/")

    def test_brings_the_scripture_a_source_cites(self):
        sources = retrieval.gather("Why does God allow evil?", "en")
        scripture = [s for s in sources if s.kind == "scripture"]
        self.assertEqual(scripture[0].ref, "ROM.8.28")
        self.assertIn("[28]", scripture[0].paragraphs[0])


class CleanTests(TestCase):
    def test_keeps_scripture_and_cited_links_only(self):
        out = assistant.clean(
            "[John 3:16](owb:JHN.3.16) [x](https://evil.example) "
            "[y](/questions/a/) [z](/questions/made-up/) ![i](/questions/a/) <b>hi</b>",
            {"/questions/a/"},
        )
        self.assertIn("[John 3:16](owb:JHN.3.16)", out)
        self.assertIn("[y](/questions/a/)", out)
        self.assertNotIn("evil.example", out)
        self.assertNotIn("made-up", out)
        self.assertNotIn("<b>", out)


@override_settings(**ON, ASK_DAILY_LIMIT=100, ASK_MONTHLY_BUDGET_USD=10)
class AskTests(TestCase):
    def setUp(self):
        cache.clear()  # the per-reader throttles
        self.client = APIClient()
        question(
            "why-evil",
            "Why does God allow evil?",
            "God gives real freedom.\n\nSee [Romans 8:28](owb:ROM.8.28).",
        )

    def post(self, q="Why does God allow evil?", language="en"):
        return self.client.post(
            "/api/ask/", {"question": q, "language": language}, format="json"
        )

    @override_settings(ANTHROPIC_API_KEY="")
    def test_off_without_a_key(self):
        self.assertEqual(self.client.get("/api/ask/").json(), {"enabled": False})
        response = self.post()
        self.assertEqual((response.status_code, response.json()["code"]), (503, "off"))

    def test_on_with_a_key(self):
        self.assertEqual(self.client.get("/api/ask/").json(), {"enabled": True})

    @mock.patch("ask.assistant._ask_claude")
    def test_answers_with_numbered_cited_sources(self, ask_claude):
        sources = retrieval.gather("Why does God allow evil?", "en")
        romans = [s.ref for s in sources].index("ROM.8.28")
        ask_claude.return_value = reply(
            text("God gives real freedom.", 0),
            text(" All things work for good.", romans),
        )
        data = self.post().json()
        self.assertEqual(data["outcome"], "answered")
        self.assertIn("[[1]](/questions/why-evil/)", data["answer"])
        self.assertIn("[[2]](owb:ROM.8.28)", data["answer"])
        self.assertEqual(
            [(s["n"], s["path"]) for s in data["sources"]],
            [(1, "/questions/why-evil/"), (2, "owb:ROM.8.28")],
        )
        row = AskedQuestion.objects.get()
        self.assertEqual(row.cost_usd, Decimal("0.03"))  # 5000×$4 + 500×$20 per M

    @mock.patch("ask.assistant._ask_claude")
    def test_a_repeat_is_answered_free(self, ask_claude):
        ask_claude.return_value = reply(text("Freedom.", 0))
        self.post()
        data = self.post("  why does god allow EVIL ").json()
        self.assertIn("Freedom.", data["answer"])
        self.assertEqual(ask_claude.call_count, 1)
        self.assertEqual(
            list(AskedQuestion.objects.values_list("outcome", flat=True)),
            ["repeat", "answered"],
        )

    @mock.patch("ask.assistant._ask_claude")
    def test_nothing_on_the_site_costs_nothing(self, ask_claude):
        data = self.post("Which pizza toppings?").json()
        self.assertEqual(data["outcome"], "no_sources")
        ask_claude.assert_not_called()

    @mock.patch("ask.assistant._ask_claude")
    def test_a_refusal_is_declined(self, ask_claude):
        ask_claude.return_value = reply(stop_reason="refusal")
        self.assertEqual(self.post().json()["outcome"], "declined")

    @override_settings(ASK_DAILY_LIMIT=1)
    @mock.patch("ask.assistant._ask_claude")
    def test_daily_limit(self, ask_claude):
        ask_claude.return_value = reply(text("Freedom.", 0))
        self.post()
        response = self.post("Why is there evil at all?")
        self.assertEqual(
            (response.status_code, response.json()["code"]), (503, "daily")
        )

    @override_settings(ASK_MONTHLY_BUDGET_USD=0.05)
    @mock.patch("ask.assistant._ask_claude")
    def test_monthly_budget(self, ask_claude):
        ask_claude.return_value = reply(text("Freedom.", 0), input_tokens=20_000)
        self.post()
        response = self.post("Why is there evil at all?")
        self.assertEqual(response.json()["code"], "monthly")

    def test_rejects_bad_input(self):
        self.assertEqual(self.post("hi").status_code, 400)
        self.assertEqual(self.post("x" * 501).status_code, 400)
        self.assertEqual(self.post(language="xx").status_code, 400)
