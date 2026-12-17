from django.core.cache import cache
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from .models import PrayerRequest


@override_settings(ROOT_URLCONF="prayer.wall_urls")
class PrayerWallTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def test_requests_wait_for_review(self):
        r = self.client.post(
            "/api/prayer/",
            {
                "language": "en",
                "first_name": "Ana Lopez",
                "text": "For my brother Luis.",
                "email": "a@example.com",
            },
            format="json",
        )
        self.assertEqual(r.status_code, 201)
        row = PrayerRequest.objects.get()
        self.assertEqual(row.status, "pending")
        self.assertEqual(row.first_name, "Ana")
        self.assertEqual(
            self.client.get("/api/prayer/?language=en").json()["results"], []
        )

    def test_the_wall_shows_approved_and_answered_only_without_email(self):
        now = timezone.now()
        PrayerRequest.objects.create(language="en", text="Pending one")
        PrayerRequest.objects.create(
            language="en",
            text="Shown one",
            status="approved",
            approved_at=now,
            email="x@example.com",
        )
        PrayerRequest.objects.create(
            language="en",
            text="Answered one",
            status="answered",
            approved_at=now,
            answer="She came!",
        )
        PrayerRequest.objects.create(
            language="es", text="Otra", status="approved", approved_at=now
        )
        rows = self.client.get("/api/prayer/?language=en").json()["results"]
        self.assertEqual({r["text"] for r in rows}, {"Shown one", "Answered one"})
        self.assertNotIn("email", rows[0])
        answered = next(r for r in rows if r["answered"])
        self.assertEqual(answered["answer"], "She came!")

    def test_praying_counts_only_on_the_wall(self):
        shown = PrayerRequest.objects.create(
            language="en", text="Shown", status="approved"
        )
        pending = PrayerRequest.objects.create(language="en", text="Pending")
        self.assertEqual(
            self.client.post(f"/api/prayer/{shown.id}/prayed/").json()["prayed"], 1
        )
        self.assertEqual(
            self.client.post(f"/api/prayer/{pending.id}/prayed/").status_code, 404
        )

    def test_bots_and_bad_input(self):
        self.client.post(
            "/api/prayer/",
            {"language": "en", "text": "Spam spam", "website": "x"},
            format="json",
        )
        self.assertFalse(PrayerRequest.objects.exists())
        bad = self.client.post(
            "/api/prayer/", {"language": "xx", "text": "Hello there"}, format="json"
        )
        self.assertEqual(bad.status_code, 400)
