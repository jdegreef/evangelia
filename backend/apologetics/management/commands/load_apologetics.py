"""Load the apologetics library (apologetics/library/) into the database.

Creates missing rows and updates rows from their files. A row an editor has
changed in the admin since it was last loaded is left alone and reported,
unless --force is given.
"""

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apologetics import library
from apologetics.models import Question, Status, Study, Term

MODELS = {"question": Question, "study": Study, "term": Term}


class Command(BaseCommand):
    help = "Load questions, studies and the glossary from apologetics/library/."

    def add_arguments(self, parser):
        parser.add_argument(
            "--force", action="store_true", help="Overwrite rows edited in the admin."
        )

    def handle(self, *args, force=False, **options):
        try:
            items = library.read()
        except library.LibraryError as e:
            raise CommandError(str(e)) from e
        counts = {"created": 0, "updated": 0, "unchanged": 0, "kept": 0}
        for item in items:
            if item.language not in settings.CONTENT_LANGUAGES:
                continue
            model = MODELS[item.model]
            fields = {"status": Status.PUBLISHED, **item.fields}
            unknown = set(fields) - set(model.LOADED_FIELDS)
            if unknown:
                raise CommandError(
                    f"{item.language}/{item.slug}: unknown fields {sorted(unknown)}"
                )
            row = model.objects.filter(slug=item.slug, language=item.language).first()
            if row is None:
                row = model(slug=item.slug, language=item.language)
                outcome = "created"
            elif row.loaded_hash and row.loaded_hash != row.fields_hash() and not force:
                self.stdout.write(
                    f"Kept {model.__name__} {item.language}/{item.slug}: "
                    "edited in the admin."
                )
                counts["kept"] += 1
                continue
            else:
                outcome = "updated"
            for name in model.LOADED_FIELDS:
                field = model._meta.get_field(name)
                setattr(row, name, fields.get(name, field.get_default()))
            new_hash = row.fields_hash()
            if outcome == "updated" and new_hash == row.loaded_hash:
                counts["unchanged"] += 1
                continue
            row.loaded_hash = new_hash
            row.save()
            counts[outcome] += 1
        self.stdout.write(
            "Apologetics library: "
            + ", ".join(f"{n} {k}" for k, n in counts.items())
            + "."
        )
