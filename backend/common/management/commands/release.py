"""Run once per deploy, before the new version goes live (render.yaml preDeployCommand)."""

import os
import urllib.request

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
        # Articles and guides in content/seed/ that are missing are created
        # published; existing ones are never touched.
        call_command("load_content_seed")
        # Topics, and tags on pieces that have none yet; keeps admin edits.
        call_command("load_topics")
        # Testimony drafts for editors to check; publishes only those a named
        # person approved in content/seed/testimonies/approved.toml.
        call_command("load_testimony_drafts")
        ensure_groups()
        self.rebuild_site()

    def rebuild_site(self):
        """Ask Render to rebuild the static site, which is prerendered from this
        content. Render only rebuilds evangelia-web by itself when frontend/
        changes, so new seed content would otherwise stay off the site.
        WEB_DEPLOY_HOOK_URL is evangelia-web's deploy hook (docs/deploy.md)."""
        url = os.environ.get("WEB_DEPLOY_HOOK_URL", "").strip()
        if not url:
            self.stdout.write(
                "WEB_DEPLOY_HOOK_URL is not set; the site is not rebuilt."
            )
            return
        try:
            request = urllib.request.Request(url, method="POST")
            with urllib.request.urlopen(request, timeout=20) as response:
                self.stdout.write(
                    f"Asked Render to rebuild the site ({response.status})."
                )
        except Exception as error:  # a failed hook must not fail the deploy
            self.stderr.write(f"Could not trigger the site rebuild: {error}")
