"""Site search over everything registered in search.registry.

On Postgres (production) it is full-text search with each language's stemming
(`english`, `spanish`), ranked by weight: a word in a title counts for more
than one in a body. Elsewhere (SQLite in local work and CI) every word must
appear somewhere in the row, ranked the same way by where it appears.
"""

import re
from functools import reduce
from operator import add

from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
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
