"""Finding what Evangelia has written that bears on a reader's question.

Uses the same registry as site search (search/registry.py), so every published
content type is a possible source, in the reader's language only. Unlike site
search, a question matches on *any* of its words, ranked by how many and where:
"Why would a good God allow suffering?" should find the answer titled "Why does
God allow evil?". Scripture comes from the passages those pieces cite, and from
a reference the question names, as Open Word Bible text.
"""

import re
from dataclasses import dataclass, field

from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
from django.db import connection

from scripture import bible, lookup
from search.engine import CONFIGS, WEIGHTS
from search.registry import Searchable, searchables

MAX_SOURCES = 6
MAX_PASSAGES = 4
# Characters of one source given to the model; a long article is cut at a
# paragraph. About 1,000 tokens.
MAX_SOURCE_CHARS = 4500
MAX_PASSAGE_CHARS = 1200

# Words too common to say anything about the question (the portable matcher
# has no stemming or stop words of its own; Postgres drops these itself).
_STOP_WORDS = """a an and are as at be but by can could did do does for from had has have how i
    if in into is it its me my no not of on or our so than that the their them then
    there these they this to too was we were what when where which who whom why will
    with would you your yo tu el la los las un una unos unas y o de del al en es son
    que qué por porqué para con como cómo se su sus lo le les mi me te nos si sí no
    ser está están hay fue era cuál cual quién quien dónde donde cuándo cuando"""
STOP = set(_STOP_WORDS.split())

OWB_LINK = re.compile(r"\(owb:([1-3]?[A-Z]{2,3}\.\d+\.\d+(?:-\d+)?)\)")


@dataclass
class Source:
    kind: str
    title: str
    # A site path ("/questions/x/") or, for Scripture, "owb:JHN.3.16".
    path: str
    paragraphs: list[str]
    ref: str = ""
    score: float = 0.0
    extra: dict = field(default_factory=dict)


def words_of(question: str) -> list[str]:
    words = re.findall(r"\w+", question.lower())
    return [w for w in dict.fromkeys(words) if len(w) > 2 and w not in STOP][:20]


def _postgres(s: Searchable, words: list[str], language: str, limit: int):
    config = CONFIGS.get(language, "simple")
    vector = None
    for f, w in s.fields.items():
        v = SearchVector(f, weight=w, config=config)
        vector = v if vector is None else vector + v
    # websearch syntax: "or" between words matches any of them.
    terms = SearchQuery(" or ".join(words), search_type="websearch", config=config)
    rows = (
        s.published(language)
        .annotate(document=vector)
        .filter(document=terms)
        .annotate(rank=SearchRank(vector, terms))
        .order_by("-rank")[:limit]
    )
    return [(row, row.rank) for row in rows]


def _portable(s: Searchable, words: list[str], language: str, limit: int):
    found = []
    for row in s.published(language)[:2000]:
        text = {f: str(getattr(row, f, "") or "").lower() for f in s.fields}
        rank = sum(
            WEIGHTS[weight]
            for f, weight in s.fields.items()
            for word in words
            if word in text[f]
        )
        if rank:
            found.append((row, rank))
    found.sort(key=lambda hit: -hit[1])
    return found[:limit]


def _paragraphs(s: Searchable, row) -> list[str]:
    """The row's text, field by field, as paragraphs up to MAX_SOURCE_CHARS."""
    paragraphs, size = [], 0
    for f in s.fields:
        if f == "title":
            continue
        for part in re.split(r"\n\s*\n", str(getattr(row, f, "") or "")):
            part = part.strip()
            if not part:
                continue
            if size + len(part) > MAX_SOURCE_CHARS:
                return paragraphs or [part[:MAX_SOURCE_CHARS]]
            paragraphs.append(part)
            size += len(part)
    return paragraphs


def content_sources(question: str, language: str) -> list[Source]:
    words = words_of(question)
    if not words:
        return []
    find = _postgres if connection.vendor == "postgresql" else _portable
    hits = []
    for s in searchables():
        for row, rank in find(s, words, language, 4):
            hits.append((rank * s.boost, s, row))
    hits.sort(key=lambda hit: -hit[0])
    sources, seen = [], set()
    for score, s, row in hits:
        path = s.path(row)
        if path in seen:
            continue
        paragraphs = _paragraphs(s, row)
        if not paragraphs:
            continue
        seen.add(path)
        sources.append(
            Source(
                kind=s.kind,
                title=s.title(row),
                path=path,
                paragraphs=paragraphs,
                score=score,
            )
        )
        if len(sources) == MAX_SOURCES:
            break
    return sources


def _passage(ref: str, language: str) -> Source | None:
    try:
        p = bible.passage(ref, language)
    except bible.BadReference:
        return None
    if p["verses"] and len(p["verses"]) > 12:
        return None
    text = " ".join(f"[{v['verse']}] {v['text']}" for v in p["verses"])
    return Source(
        kind="scripture",
        title=ref,
        path=f"owb:{ref}",
        paragraphs=[text[:MAX_PASSAGE_CHARS]],
        ref=ref,
    )


def scripture_sources(
    question: str, language: str, content: list[Source]
) -> list[Source]:
    """Open Word Bible passages: one the question names, then those the sources cite."""
    if language not in bible.languages():
        return []
    refs = []
    named = lookup.reference(question)
    if named:
        refs.append(named)
    for source in content:
        refs += OWB_LINK.findall("\n".join(source.paragraphs))
    passages = []
    for ref in dict.fromkeys(refs):
        passage = _passage(ref, language)
        if passage:
            passages.append(passage)
        if len(passages) == MAX_PASSAGES:
            break
    return passages


def gather(question: str, language: str) -> list[Source]:
    content = content_sources(question, language)
    return content + scripture_sources(question, language, content)
