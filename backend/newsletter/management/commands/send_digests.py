from django.core.management.base import BaseCommand
from django.utils import timezone

from newsletter.emails import send_digest
from newsletter.models import Digest


class Command(BaseCommand):
    help = "Send every weekly email that is marked ready and due today or earlier."

    def handle(self, *args, **options):
        due = Digest.objects.filter(
            status=Digest.Status.READY, send_on__lte=timezone.localdate()
        )
        for digest in due:
            sent = send_digest(digest)
            self.stdout.write(f"{digest}: sent to {sent}")
