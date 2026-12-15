from collections import Counter

from django.core.management.base import BaseCommand

from editorial import translations


class Command(BaseCommand):
    help = "List seed files (questions, guides, courses, plans) not yet translated."

    def add_arguments(self, parser):
        parser.add_argument("--language", help="Only this language, e.g. pt")
        parser.add_argument(
            "--write-pending",
            action="store_true",
            help="Rewrite translations_pending.txt with everything missing now.",
        )

    def handle(self, *args, language=None, write_pending=False, **options):
        rows = [r for r in translations.missing() if not language or r[0] == language]
        if write_pending:
            body = "".join(f"{lang} {path}\n" for lang, path in translations.missing())
            header = "# Translations still to write. See editorial/translations.py.\n"
            translations.PENDING_FILE.write_text(header + body, encoding="utf-8")
        for lang, path in rows:
            self.stdout.write(f"{lang} {path}")
        counts = Counter(lang for lang, _ in rows)
        summary = (
            ", ".join(f"{lang}: {n}" for lang, n in sorted(counts.items())) or "none"
        )
        self.stdout.write(self.style.SUCCESS(f"Missing translations: {summary}"))
