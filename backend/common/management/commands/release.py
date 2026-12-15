"""Run once per deploy, before the new version goes live (render.yaml preDeployCommand)."""

from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Apply migrations and load the bundled content for a deploy."

    def handle(self, *args, **options):
        call_command("migrate", interactive=False)
        # Creates only the share resources that are missing; never overwrites edits.
        call_command("load_share_seed")
        # Creates or updates the apologetics library; keeps rows edited in the admin.
        call_command("load_apologetics")
