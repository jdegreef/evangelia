"""Run once per deploy, before the new version goes live (render.yaml preDeployCommand)."""

from django.core.management import call_command
from django.core.management.base import BaseCommand

from editorial.workflow import ensure_groups


class Command(BaseCommand):
    help = "Apply migrations and set up the editorial groups for a deploy."

    def handle(self, *args, **options):
        call_command("migrate", interactive=False)
        ensure_groups()
