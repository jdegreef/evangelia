"""Bible references in the bundled content name the verse they show.

The Open Word Bible text here (scripture/data/) is numbered as English Bibles
are: a psalm's title is not verse 1, and Micah 5:2 is 5:2. A reference moved by
one verse still loads, so nothing else notices that the wrong verse is shown.
"""

import re
import unicodedata
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

from . import bible

BASE = Path(settings.BASE_DIR)
SEEDS = ["apologetics/library", "content/seed", "learn/seed", "share/seed"]
LINK = re.compile(r"\[([^\]]*)\]\(owb:([^)\s]+)\)")
# The chapter and verse at the end of a label, in any script: "Psalm 42:5",
# "Psaume 42.5", "诗篇42:5-6".
LABEL = re.compile(r"(\d+)\s*[:.,：]\s*(\d+)(?:\s*[-–]\s*(\d+))?\s*$")
QUOTED = re.compile(
    r"[\"“«]([^\"“”«»\n]{12,}?)[\"”»][.,;]?\s*\(\[[^\]]*\]\(owb:([^)\s]+)\)"
)
REF = re.compile(r"\b[1-3]?[A-Z]{2,3}\.\d+(?:\.\d+(?:-\d+)?)?(?![\w.])")


def plain(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(re.findall(r"\w+", text))


def words(ref: str, language: str, around: int = 0) -> str:
    """The passage's words, with up to `around` verses either side."""
    book, chapter, first, last = bible.parse(ref)
    if first is not None:
        ref = f"{book}.{chapter}.{max(1, first - around)}-{last + around}"
    try:
        verses = bible.passage(ref, language)["verses"]
    except bible.BadReference:  # test_every_reference_exists reports it
        return ""
    return plain(" ".join(v["text"] for v in verses))


def seed_files():
    for root in SEEDS:
        for path in sorted((BASE / root).rglob("*")):
            if path.suffix not in (".md", ".toml"):
                continue
            names = {*path.relative_to(BASE).parts, *path.name.split(".")}
            language = next((x for x in settings.CONTENT_LANGUAGES if x in names), "en")
            text = path.read_text(encoding="utf-8")
            yield str(path.relative_to(BASE)), language, text


class ReferenceTests(SimpleTestCase):
    def test_every_reference_exists(self):
        bad, seen = [], {}
        for name, language, text in seed_files():
            for ref in set(REF.findall(text)):
                if ref.split(".")[0] not in bible.BOOK_CODES:
                    continue
                key = (ref, language)
                if key not in seen:
                    try:
                        bible.passage(ref, language)
                        seen[key] = True
                    except bible.BadReference:
                        seen[key] = False
                if not seen[key]:
                    bad.append(f"{name}: {ref}")
        self.assertEqual(bad, [], "References to verses that do not exist")

    def test_a_link_shows_the_verse_its_label_names(self):
        bad = []
        for name, _, text in seed_files():
            for label, ref in LINK.findall(text):
                named = LABEL.search(label)
                _, chapter, first, last = bible.parse(ref)
                if not named or first is None:
                    continue
                start = int(named[2])
                end = int(named[3] or start)
                if int(named[1]) != chapter or not first <= start <= end <= last:
                    bad.append(f"{name}: [{label}] → {ref}")
        self.assertEqual(bad, [], "Links whose label names another verse")

    def test_a_quotation_is_not_from_the_verse_next_door(self):
        """Wording may be shortened or paraphrased, but words found only just
        outside the reference mean the reference is off."""
        bad = []
        for name, language, text in seed_files():
            for quote, ref in QUOTED.findall(text):
                parts = [plain(p) for p in re.split(r"\.\.\.|…|\[[^\]]*\]", quote)]
                parts = [p for p in parts if len(p) > 8]
                if not parts or all(p in words(ref, language) for p in parts):
                    continue
                if all(p in words(ref, language, around=2) for p in parts):
                    bad.append(f"{name}: “{quote}” → {ref}")
        self.assertEqual(bad, [], "Quotations from a verse beside the reference")
