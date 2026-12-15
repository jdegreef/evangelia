"""Read the Markdown files under apologetics/library/.

Layout, one folder per language:

    library/<language>/questions/<slug>.md   a Question
    library/<language>/<section>/<slug>.md   a Study (path, compare, evidence)
    library/<language>/glossary.md           every Term

A question or study file starts with front matter between `---` lines, one
`key: value` per line; `passages` and `related` are comma-separated lists. A
question's short answer comes first, then a line `<!-- essay -->`, then the
essay. The glossary is a run of entries, each headed `## Term {#slug}`,
optionally followed by `passages:` and `related:` lines, then the definition.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "library"
SECTIONS = ["path", "compare", "evidence"]
LISTS = {"passages", "related"}
ESSAY = "<!-- essay -->"
TERM = re.compile(r"^## (.+?) \{#([a-z0-9-]+)\}\s*$", re.M)


@dataclass
class Item:
    model: str  # "question", "study" or "term"
    slug: str
    language: str
    fields: dict = field(default_factory=dict)


class LibraryError(ValueError):
    pass


def _meta_line(line: str, where: str) -> tuple[str, object]:
    key, sep, value = line.partition(":")
    if not sep:
        raise LibraryError(f"{where}: expected 'key: value', got {line!r}")
    key, value = key.strip(), value.strip()
    if key in LISTS:
        return key, [v.strip() for v in value.split(",") if v.strip()]
    if key == "order":
        return key, int(value)
    return key, value


def parse_file(text: str, where: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        raise LibraryError(f"{where}: no front matter")
    head, sep, body = text[4:].partition("\n---\n")
    if not sep:
        raise LibraryError(f"{where}: front matter is not closed")
    meta = dict(_meta_line(line, where) for line in head.splitlines() if line.strip())
    return meta, body.strip()


def parse_glossary(text: str, language: str, where: str) -> list[Item]:
    items = []
    parts = TERM.split(text)
    # parts: [preamble, title, slug, body, title, slug, body, ...]
    for order, i in enumerate(range(1, len(parts), 3)):
        title, slug, body = parts[i], parts[i + 1], parts[i + 2].strip()
        fields = {"title": title.strip(), "order": order, "passages": [], "related": []}
        lines = body.splitlines()
        while lines and re.match(r"^(passages|related):", lines[0]):
            key, value = _meta_line(lines.pop(0), where)
            fields[key] = value
        fields["body"] = "\n".join(lines).strip()
        items.append(Item("term", slug, language, fields))
    return items


def read(root: Path | None = None) -> list[Item]:
    items: list[Item] = []
    root = root or ROOT
    for lang_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        language = lang_dir.name
        for path in sorted((lang_dir / "questions").glob("*.md")):
            meta, body = parse_file(path.read_text(encoding="utf-8"), str(path))
            short, sep, essay = body.partition(ESSAY)
            if not sep:
                raise LibraryError(f"{path}: no {ESSAY} line")
            meta.update(short_answer=short.strip(), body=essay.strip())
            items.append(Item("question", path.stem, language, meta))
        for section in SECTIONS:
            for path in sorted((lang_dir / section).glob("*.md")):
                meta, body = parse_file(path.read_text(encoding="utf-8"), str(path))
                meta.update(section=section, body=body)
                items.append(Item("study", path.stem, language, meta))
        glossary = lang_dir / "glossary.md"
        if glossary.exists():
            items += parse_glossary(
                glossary.read_text(encoding="utf-8"), language, str(glossary)
            )
    return items
