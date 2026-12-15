"""Placeholder testimonies for local development, so the Testimonies pages
have something to show. Every one is marked SAMPLE and names no one: they are
not stories and must never reach the live site (CLAUDE.md: never invent a
story). Refuses to run unless DJANGO_DEBUG is on.

    uv run python manage.py seed_sample_testimonies
"""

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from content.models import (
    Story,
    TestimonyCollection,
    TestimonyCollectionTranslation,
)

PART = {
    "en": "Placeholder text to show the layout. This is not a real testimony.",
    "es": "Texto de ejemplo para mostrar el diseño. No es un testimonio real.",
    "pt": "Texto de exemplo para mostrar o layout. Este não é um testemunho real.",
}
SOURCE = {
    "en": "Sample data for development",
    "es": "Datos de ejemplo",
    "pt": "Dados de exemplo",
}
SAMPLES = [
    # slug, category, background, country, year, video, verification
    ("sample-conversion", "conversion", "atheist", "CR", 1998, "", "church"),
    ("sample-conversion-2", "conversion", "muslim", "", 2015, "", "self_reported"),
    ("sample-miracle", "miracle", "", "ES", 2021, "", "documented"),
    ("sample-prayer", "prayer", "", "MX", 2008, "", "self_reported"),
    ("sample-ministry", "ministry", "", "IN", 1987, "", "published"),
    (
        "sample-deliverance",
        "deliverance",
        "addiction",
        "US",
        2019,
        "https://www.youtube.com/watch?v=aqz-KE-bpKQ",
        "church",
    ),
]
TITLE = {
    "en": "Sample testimony: {}",
    "es": "Testimonio de ejemplo: {}",
    "pt": "Testemunho de exemplo: {}",
}


class Command(BaseCommand):
    help = "Add SAMPLE placeholder testimonies (development only)."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Development only: sample testimonies are not real.")
        today = timezone.localdate()
        for i, (slug, category, background, country, year, video, check) in enumerate(
            SAMPLES
        ):
            for language in settings.CONTENT_LANGUAGES:
                text = PART.get(language, PART["en"])
                Story.objects.update_or_create(
                    slug=slug,
                    language=language,
                    defaults={
                        "title": TITLE.get(language, TITLE["en"]).format(category),
                        "summary": text,
                        "category": category,
                        "background": background,
                        "person_name": "SAMPLE",
                        "protect_identity": category == "conversion" and i == 1,
                        "country": country,
                        "year": year,
                        "before": text,
                        "turning_point": text,
                        "after": text,
                        "key_verse": "2CO.5.17",
                        "video_url": video,
                        "verification": check,
                        "verification_note": text if check != "self_reported" else "",
                        "source": SOURCE.get(language, SOURCE["en"]),
                        "consent_on_file": True,
                        "status": "published",
                        "published_at": timezone.now(),
                        "featured_from": today if i == 0 else None,
                    },
                )
        collection, _ = TestimonyCollection.objects.update_or_create(
            slug="sample-collection",
            defaults={"story_slugs": ["sample-conversion", "sample-conversion-2"]},
        )
        for language in settings.CONTENT_LANGUAGES:
            TestimonyCollectionTranslation.objects.update_or_create(
                collection=collection,
                language=language,
                defaults={
                    "title": TITLE.get(language, TITLE["en"]).format("collection"),
                    "description": PART.get(language, PART["en"]),
                },
            )
        self.stdout.write(self.style.SUCCESS(f"{len(SAMPLES)} sample testimonies."))
