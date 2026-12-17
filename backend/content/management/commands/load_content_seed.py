"""Load the bundled articles and guides in content/seed/ into the database.

Each file is `content/seed/<kind>/<language>/<slug>.md`, where kind is
`articles` or `guides`: front matter, then the body in Markdown.

    ---
    title: The Great Commission, verse by verse
    summary: One or two sentences (also the search snippet).
    passages: MAT.28.16-20, ACT.1.8
    ---
    Body in Markdown. References like MAT.28.19 become popovers.

Missing rows are created published (James approved this content; English is
`original`, Spanish and Portuguese `ai_translation`). A row that exists is
never touched, so edits in the admin survive every deploy.

    uv run python manage.py load_content_seed
"""

import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from content.models import Article, Entry, Guide

ROOT = Path(__file__).resolve().parents[2] / "seed"
KINDS = {"articles": Article, "guides": Guide}
SOURCE_LANGUAGE = "en"


def unquote(value: str) -> str:
    """A value written wholly in double quotes, YAML style ("Why…: \\"a\\""),
    without its quotes. Anything else is kept as written."""
    if len(value) >= 2 and value[0] == value[-1] == '"':
        try:
            found = json.loads(value)
        except ValueError:
            return value
        if isinstance(found, str):
            return found
    return value


def parse(text: str, name: str) -> dict:
    if not text.startswith("---\n"):
        raise CommandError(f"{name}: no front matter")
    head, sep, body = text[4:].partition("\n---\n")
    if not sep:
        raise CommandError(f"{name}: front matter is not closed")
    meta = {}
    for line in head.splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = unquote(value.strip())
    if not meta.get("title") or not body.strip():
        raise CommandError(f"{name}: needs a title and a body")
    unknown = set(meta) - {"title", "summary", "passages"}
    if unknown:
        raise CommandError(f"{name}: unknown fields {sorted(unknown)}")
    passages = [p.strip() for p in meta.get("passages", "").split(",") if p.strip()]
    return {
        "title": meta["title"],
        "summary": meta.get("summary", ""),
        "passages": passages,
        "body": body.strip() + "\n",
    }


def read(root: Path = ROOT):
    """[(model, slug, language, fields)] for every seed file."""
    items = []
    for kind, model in KINDS.items():
        for path in sorted((root / kind).glob("*/*.md")):
            language = path.parent.name
            fields = parse(
                path.read_text(encoding="utf-8"), f"{kind}/{language}/{path.name}"
            )
            items.append((model, path.stem, language, fields))
    return items


class Command(BaseCommand):
    help = "Create the bundled articles and guides that don't exist yet (published)."

    def handle(self, *args, **options):
        made = 0
        now = timezone.now()
        for model, slug, language, fields in read():
            if language not in settings.CONTENT_LANGUAGES:
                continue
            if model.objects.filter(slug=slug, language=language).exists():
                continue
            row = model(
                slug=slug,
                language=language,
                status=Entry.Status.PUBLISHED,
                published_at=now,
                source_type=(
                    Entry.Source.ORIGINAL
                    if language == SOURCE_LANGUAGE
                    else Entry.Source.AI_TRANSLATION
                ),
                **fields,
            )
            row.full_clean()
            row.save()
            made += 1
            self.stdout.write(f"Created {model.__name__.lower()} {language}/{slug}")
        self.stdout.write(f"Articles and guides: {made} created.")
