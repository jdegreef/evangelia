"""Load the testimony drafts in content/seed/testimonies/ for editors to review.

Each file is `<slug>.<language>.toml`: a published or historical testimony,
summarised in Evangelia's own words from the source it cites. Missing rows are
created as DRAFTS; nothing is ever published or overwritten here. An editor
checks each against its source and publishes it in the admin (CLAUDE.md: a
testimony must be true and say where it comes from).

    uv run python manage.py load_testimony_drafts
"""

import tomllib
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from content.models import Entry, Story

ROOT = Path(__file__).resolve().parents[2] / "seed" / "testimonies"
FIELDS = {
    "title",
    "summary",
    "category",
    "background",
    "person_name",
    "country",
    "place",
    "year",
    "before",
    "turning_point",
    "after",
    "body",
    "key_verse",
    "verification",
    "verification_note",
    "source",
    "source_url",
    "editor_notes",
}
REQUIRED = {"title", "category", "turning_point", "source", "verification"}


def read(root: Path = ROOT) -> list[tuple[str, str, dict]]:
    items = []
    for path in sorted(root.glob("*.toml")):
        slug, _, language = path.stem.rpartition(".")
        if not slug or not language:
            raise CommandError(f"{path.name}: name it <slug>.<language>.toml")
        data = tomllib.loads(path.read_text())
        unknown = set(data) - FIELDS
        missing = REQUIRED - set(data)
        if unknown or missing:
            raise CommandError(
                f"{path.name}: unknown {sorted(unknown)}, missing {sorted(missing)}"
            )
        items.append((slug, language, data))
    return items


class Command(BaseCommand):
    help = "Create the bundled testimony drafts that don't exist yet (never publishes)."

    def handle(self, *args, **options):
        made = 0
        for slug, language, data in read():
            if language not in settings.CONTENT_LANGUAGES:
                continue
            if Story.objects.filter(slug=slug, language=language).exists():
                continue
            story = Story(
                slug=slug, language=language, status=Entry.Status.DRAFT, **data
            )
            story.full_clean()
            story.save()
            made += 1
            self.stdout.write(f"Created draft {language}/{slug}")
        if not made:
            self.stdout.write("Nothing to do: every testimony draft exists already.")
