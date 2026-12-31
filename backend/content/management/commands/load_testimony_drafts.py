"""Load the testimony drafts in content/seed/testimonies/ for editors to review.

Each file is `<slug>.<language>.toml`: a published or historical testimony,
summarised in Evangelia's own words from the source it cites. Missing rows are
created as DRAFTS for an editor to check against the source (CLAUDE.md: a
testimony must be true and say where it comes from).

approved.toml lists the slugs a named person has read and approved. Those are
published with the file's text, once: a row that has ever been published, or
that an editor has marked reviewed in the admin, is never touched again, so
later edits and unpublishing in the admin stand.

    uv run python manage.py load_testimony_drafts
"""

import tomllib
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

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
    for path in sorted(root.glob("*.*.toml")):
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


def approvals(root: Path = ROOT) -> dict[str, dict]:
    """{slug: {reviewed_by, reviewed_at}} from approved.toml."""
    approved = tomllib.loads((root / "approved.toml").read_text())
    slugs = {slug for slug, _, _ in read(root)}
    for slug, review in approved.items():
        if slug not in slugs:
            raise CommandError(f"approved.toml: no testimony called {slug}")
        if set(review) != {"reviewed_by", "reviewed_at"} or not review["reviewed_by"]:
            raise CommandError(f"approved.toml: {slug} needs reviewed_by, reviewed_at")
    return approved


class Command(BaseCommand):
    help = "Create missing testimony drafts and publish those in approved.toml."

    def handle(self, *args, **options):
        changed = 0
        approved = approvals()
        for slug, language, data in read():
            if language not in settings.CONTENT_LANGUAGES:
                continue
            story = Story.objects.filter(slug=slug, language=language).first()
            review = approved.get(slug)
            if story and (
                not review
                or story.status != Entry.Status.DRAFT
                or story.published_at
                or story.reviewed_by
            ):
                continue
            story = story or Story(slug=slug, language=language)
            for field, value in data.items():
                setattr(story, field, value)
            if review:
                story.status = Entry.Status.PUBLISHED
                story.published_at = timezone.now()
                story.reviewed_by = review["reviewed_by"]
                story.reviewed_at = review["reviewed_at"]
            story.full_clean()
            story.save()
            changed += 1
            done = "Published" if review else "Created draft"
            self.stdout.write(f"{done} {language}/{slug}")
        if not changed:
            self.stdout.write("Nothing to do: no new or newly approved testimonies.")
