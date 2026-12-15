from django.core.management.base import BaseCommand

from editorial.workflow import ensure_groups


class Command(BaseCommand):
    help = "Make the Writers, Translators and Editors groups and their permissions."

    def handle(self, *args, **options):
        ensure_groups()
        self.stdout.write("Editorial groups are ready.")
