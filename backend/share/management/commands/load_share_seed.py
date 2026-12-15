"""Load the seed resources (share/seed/) into the database.

By default only resources missing from the database are created, so an
editor's changes in the admin survive every deploy. `--update` rewrites the
seeded resources from the files, sections and all.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from share import seed
from share.models import Resource, Section


class Command(BaseCommand):
    help = "Create the seed resources for sharing the faith that are missing."

    def add_arguments(self, parser):
        parser.add_argument(
            "--update",
            action="store_true",
            help="Overwrite resources that exist with the seed files.",
        )

    @transaction.atomic
    def handle(self, *args, update=False, **options):
        created = updated = 0
        for s in seed.load_all():
            row = Resource.objects.filter(slug=s.slug, language=s.language).first()
            if row and not update:
                continue
            fields = {
                "kind": s.kind,
                "title": s.title,
                "summary": s.summary,
                "intro": s.intro,
                "closing": s.closing,
                "share_text": s.share_text,
                "card_ref": s.card_ref,
                "order": s.order,
                "status": Resource.Status.PUBLISHED,
            }
            if row:
                Resource.objects.filter(pk=row.pk).update(**fields)
                row.sections.all().delete()
                updated += 1
            else:
                row = Resource.objects.create(
                    slug=s.slug, language=s.language, **fields
                )
                created += 1
            Section.objects.bulk_create(
                Section(
                    resource=row, order=i, heading=x.heading, body=x.body, refs=x.refs
                )
                for i, x in enumerate(s.sections)
            )
        self.stdout.write(f"Share resources: {created} created, {updated} updated.")
