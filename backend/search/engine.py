"""Site search over everything registered in search.registry.

On Postgres (production) it is full-text search with each language's stemming
(`english`, `spanish`), ranked by weight: a word in a title counts for more
than one in a body. Elsewhere (SQLite in local work and CI) every word must
appear somewhere in the row, ranked the same way by where it appears.
"""

import re
import unicodedata
from collections import Counter
from functools import reduce
from operator import add

from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
from django.core.cache import cache
from django.db import connection
from django.db.models import Q

from .registry import Searchable, searchables

# Postgres text-search configurations by content language. A language not
# listed here is searched without stemming.
CONFIGS = {"en": "english", "es": "spanish", "pt": "portuguese", "fr": "french"}
WEIGHTS = {"A": 1.0, "B": 0.4, "C": 0.2, "D": 0.1}
MAX_QUERY = 200


def _postgres(s: Searchable, query: str, language: str, limit: int):
    config = CONFIGS.get(language, "simple")
    vector = reduce(
        add,
        (SearchVector(f, weight=w, config=config) for f, w in s.fields.items()),
    )
    terms = SearchQuery(query, search_type="websearch", config=config)
    rows = (
        s.published(language)
        .annotate(document=vector)
        .filter(document=terms)
        .annotate(rank=SearchRank(vector, terms))
        .order_by("-rank")[:limit]
    )
    return [(row, row.rank) for row in rows]


def _portable(s: Searchable, query: str, language: str, limit: int):
    words = re.findall(r"\w+", query.lower())
    if not words:
        return []
    rows = s.published(language)
    for word in words:
        rows = rows.filter(
            reduce(
                lambda a, b: a | b, (Q(**{f"{f}__icontains": word}) for f in s.fields)
            )
        )
    found = []
    for row in rows[:500]:
        rank = sum(
            WEIGHTS[weight]
            for f, weight in s.fields.items()
            for word in words
            if word in str(getattr(row, f, "") or "").lower()
        )
        found.append((row, rank))
    found.sort(key=lambda hit: -hit[1])
    return found[:limit]


# The shortest word worth guessing at: shorter ones are close to too many others.
MIN_CORRECTED = 5
VOCABULARY_SECONDS = 3600
# Written without spaces between words, so there is no list of words to check.
UNSPACED = {"zh", "ja"}


def _vocabulary(language: str) -> dict[str, int]:
    """Every word on the site in a language, with how often it is used."""
    key = f"search:vocabulary:{language}"
    words = cache.get(key)
    if words is None:
        count = Counter()
        for s in searchables():
            for row in s.published(language):
                for f in s.fields:
                    text = str(getattr(row, f, "") or "").lower()
                    count.update(re.findall(r"[^\W\d_]{3,}", text))
        words = dict(count)
        cache.set(key, words, VOCABULARY_SECONDS)
    return words


def _bare(word: str) -> str:
    """A word without its accents: "oração" as a phone without them types it."""
    return "".join(
        c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c)
    )


def same_letters(a: str, b: str) -> bool:
    """Whether two words differ only in accents and capitals."""
    return _bare(a.lower()) == _bare(b.lower())


def _slips(a: str, b: str, most: int) -> int:
    """How many letters were missed, added, changed or swapped with the next to
    get from one word to the other; `most` + 1 when it is more than that."""
    if abs(len(a) - len(b)) > most:
        return most + 1
    before, row = [], list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        older, before, row = before, row, [i]
        for j, y in enumerate(b, 1):
            cost = min(before[j] + 1, row[j - 1] + 1, before[j - 1] + (x != y))
            if i > 1 and j > 1 and x == b[j - 2] and a[i - 2] == y:
                cost = min(cost, older[j - 2] + 1)
            row.append(cost)
        if min(row) > most:
            return most + 1
    return row[-1]


def correct(query: str, language: str) -> str | None:
    """The query with its misspelled words put right ("depresion" becomes
    "depression"), or None when nothing on the site is spelled close to it.

    It is strict on purpose: one slip (two in a word of ten letters or more),
    never in the first letter. A subject the site doesn't cover must say so
    rather than turn into another word ("abortion" is not "abolition").
    """
    if language in UNSPACED:
        return None
    vocabulary = _vocabulary(language)
    changed = False

    def fix(match):
        nonlocal changed
        word = match.group().lower()
        if len(word) < 3 or word in vocabulary:
            return match.group()
        typed = _bare(word)
        if not typed:
            return match.group()
        most = 0 if len(word) < MIN_CORRECTED else 1 if len(word) < 10 else 2
        near = []
        for known, times in vocabulary.items():
            bare = _bare(known)
            if bare[:1] != typed[0]:
                continue
            slips = _slips(typed, bare, most)
            if slips <= most:
                near.append((slips, -times, known))
        if not near:
            return match.group()
        changed = True
        return min(near)[2]

    fixed = re.sub(r"[^\W\d_]+", fix, query.strip()[:MAX_QUERY])
    return fixed if changed else None


def _plain(text: str, length: int = 220) -> str:
    """A short plain-text excerpt of Markdown."""
    text = re.sub(r"[#*_>`\[\]]|\(https?://[^)]*\)", "", text or "")
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= length else text[:length].rsplit(" ", 1)[0] + "…"


def result(s: Searchable, row) -> dict:
    summary = s.summary(row)
    if not summary:
        last_field = list(s.fields)[-1]
        summary = _plain(str(getattr(row, last_field, "") or ""))
    return {
        "kind": s.kind,
        "title": s.title(row),
        "summary": summary,
        "path": s.path(row),
        **s.extra(row),
    }


def search(query: str, language: str, kinds=None, limit: int = 20) -> list[dict]:
    query = query.strip()[:MAX_QUERY]
    if not query:
        return []
    find = _postgres if connection.vendor == "postgresql" else _portable
    hits = []
    for s in searchables():
        if kinds and s.kind not in kinds:
            continue
        hits += [
            (rank * s.boost, s, row) for row, rank in find(s, query, language, limit)
        ]
    hits.sort(key=lambda hit: -hit[0])
    return [result(s, row) for _, s, row in hits[:limit]]
