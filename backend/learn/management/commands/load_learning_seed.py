from django.apps import apps
from django.core.management.base import BaseCommand

from learn.seeding import load


class Command(BaseCommand):
    help = "Create the starter courses, plans and presentations that don't exist yet."

    def add_arguments(self, parser):
        parser.add_argument(
            "--publish", action="store_true", help="Publish them instead of drafts."
        )

    def handle(self, *args, publish=False, **options):
        made = load(apps.get_model, publish=publish)
        for line in made:
            self.stdout.write(f"Created {line}")
        if not made:
            self.stdout.write("Nothing to do: every starter piece exists already.")
