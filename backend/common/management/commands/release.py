"""Run once per deploy, before the new version goes live (render.yaml preDeployCommand)."""

from django.core.management import call_command
from django.core.management.base import BaseCommand

from editorial.workflow import ensure_groups


class Command(BaseCommand):
    help = (
        "Apply migrations, load the bundled content and set up the editorial"
        " groups for a deploy."
    )

    def handle(self, *args, **options):
        call_command("migrate", interactive=False)
        # Creates only the share resources that are missing; never overwrites edits.
        call_command("load_share_seed")
        # Courses, plans and presentations in learn/seed/ that are missing are
        # created published (approved content); existing ones are never touched.
        call_command("load_learning_seed", publish=True)
        # Creates or updates the apologetics library; keeps rows edited in the admin.
        call_command("load_apologetics")
        # Testimony drafts for editors to check and publish; never publishes.
        call_command("load_testimony_drafts")
        ensure_groups()
