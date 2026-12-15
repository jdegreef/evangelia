from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from content.models import Entry, Story, Topic
from newsletter.models import Digest

# Verses the weekly email cycles through when an editor has not chosen one.
VERSES = [
    "JHN.3.16-17",
    "ROM.5.8",
    "1CO.15.3-4",
    "EPH.2.8-9",
    "1PE.3.15",
    "JHN.14.6",
    "MAT.11.28-30",
    "ROM.10.9",
    "2CO.5.17",
    "PSA.23.1-3",
    "ISA.53.5-6",
    "JHN.11.25-26",
    "ROM.8.38-39",
    "1JN.1.9",
    "MAT.28.19-20",
    "PHP.4.6-7",
    "HEB.11.1",
    "JHN.1.1-3",
    "COL.1.15-17",
    "REV.21.3-4",
]


class Command(BaseCommand):
    help = (
        "Draft the coming weeks' emails in each language: a question, a story and a "
        "verse not used recently. An editor reviews each and marks it ready."
    )

    def add_arguments(self, parser):
        parser.add_argument("--weeks", type=int, default=1)

    def handle(self, *args, weeks, **options):
        today = timezone.localdate()
        first = today + timedelta(
            days=(settings.NEWSLETTER_WEEKDAY - today.weekday()) % 7
        )
        for week in range(weeks):
            send_on = first + timedelta(weeks=week)
            for language in settings.CONTENT_LANGUAGES:
                if Digest.objects.filter(send_on=send_on, language=language).exists():
                    continue
                digest = Digest.objects.create(
                    send_on=send_on,
                    language=language,
                    question=self._question(language),
                    story=self._story(language),
                    verse=self._verse(language),
                )
                self.stdout.write(f"Drafted {digest}")

    def _past(self, language, field):
        return Digest.objects.filter(language=language).values_list(field, flat=True)

    def _question(self, language):
        used = set(self._past(language, "question"))
        topics = Topic.objects.filter(translations__language=language)
        return topics.exclude(id__in=used).first() or topics.order_by("?").first()

    def _story(self, language):
        used = set(self._past(language, "story"))
        stories = Story.objects.filter(language=language, status=Entry.Status.PUBLISHED)
        return stories.exclude(id__in=used).first() or stories.order_by("?").first()

    def _verse(self, language):
        recent = list(
            Digest.objects.filter(language=language)
            .order_by("-send_on")
            .values_list("verse", flat=True)[: len(VERSES) - 1]
        )
        return next((v for v in VERSES if v not in recent), VERSES[0])
