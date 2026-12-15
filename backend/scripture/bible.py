"""The Open Word Bible text, bundled.

Evangelia quotes the Open Word Bible, Balanced level (OWB-B, CC0,
openwordbible.org). Each language's text ships as
`scripture/data/owb-<language>-b.json.gz`, built by scripts/build_owb_bible.py
from a checkout of the open-word-bible repository, so a lookup needs no
network. The text is imported, never edited: a wording problem belongs in the
open-word-bible repository.

Verse ids are BBCCCVVV ints as strings (book number in canonical order, then
chapter and verse). Where OWB prints two verses as one, the text sits under
the first id and `joined` maps the others to it.

References are written the way Logia and Open Word Bible write them: USFM book
codes, `JHN.3.16`, `JHN.3.16-18`, or a whole chapter `JHN.3`.
"""

import gzip
import json
import re
from functools import cache
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

BOOK_CODES = [
    "GEN", "EXO", "LEV", "NUM", "DEU", "JOS", "JDG", "RUT", "1SA", "2SA", "1KI", "2KI", "1CH", "2CH",
    "EZR", "NEH", "EST", "JOB", "PSA", "PRO", "ECC", "SNG", "ISA", "JER", "LAM", "EZK", "DAN", "HOS",
    "JOL", "AMO", "OBA", "JON", "MIC", "NAM", "HAB", "ZEP", "HAG", "ZEC", "MAL",
    "MAT", "MRK", "LUK", "JHN", "ACT", "ROM", "1CO", "2CO", "GAL", "EPH", "PHP", "COL", "1TH", "2TH",
    "1TI", "2TI", "TIT", "PHM", "HEB", "JAS", "1PE", "2PE", "1JN", "2JN", "3JN", "JUD", "REV",
]  # fmt: skip
REF = re.compile(r"^([1-3]?[A-Z]{2,3})\.(\d{1,3})(?:\.(\d{1,3})(?:-(\d{1,3}))?)?$")
MAX_VERSES = 200


class BadReference(ValueError):
    pass


def languages() -> list[str]:
    return sorted(
        p.name[len("owb-") : -len("-b.json.gz")] for p in DATA.glob("owb-*-b.json.gz")
    )


@cache
def edition(language: str) -> dict:
    path = DATA / f"owb-{language}-b.json.gz"
    if not path.exists():
        raise LookupError(language)
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def parse(ref: str) -> tuple[str, int, int | None, int | None]:
    m = REF.match(ref.strip())
    if not m or m[1] not in BOOK_CODES:
        raise BadReference(ref)
    chapter = int(m[2])
    first = int(m[3]) if m[3] else None
    last = int(m[4]) if m[4] else first
    if first is not None and last < first:
        raise BadReference(ref)
    return m[1], chapter, first, last


def passage(ref: str, language: str = "en") -> dict:
    """The verses of a reference: {ref, book, chapter, verses: [{verse, text}], edition}."""
    book, chapter, first, last = parse(ref)
    data = edition(language)
    base = (BOOK_CODES.index(book) + 1) * 1_000_000 + chapter * 1000
    verses_text, joined = data["verses"], data["joined"]
    verses = []
    for n in range(first or 1, (last or 999) + 1):
        vid = str(base + n)
        if vid in verses_text:
            verses.append({"verse": n, "text": verses_text[vid]})
        elif vid in joined:
            continue  # printed with the verse before it
        elif first is None:
            break  # end of the chapter
        if len(verses) > MAX_VERSES:
            raise BadReference(ref)
    if not verses:
        raise BadReference(ref)
    meta = data["meta"]
    return {
        "ref": ref,
        "book": book,
        "chapter": chapter,
        "verses": verses,
        "edition": {
            k: meta[k] for k in ("title", "edition", "level_name", "licence", "url")
        },
    }
