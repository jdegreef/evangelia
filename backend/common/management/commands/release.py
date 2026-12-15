"""Run once per deploy, before the new version goes live (render.yaml preDeployCommand)."""

from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Apply migrations and load the bundled library for a deploy."

    def handle(self, *args, **options):
        call_command("migrate", interactive=False)
        call_command("load_apologetics")
