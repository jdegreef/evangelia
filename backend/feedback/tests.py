from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Feedback


class FeedbackTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def post(self, **over):
        body = {
            "path": "/questions/doubt/",
            "language": "en",
            "kind": "mistake",
            "message": "Typo in the second paragraph.",
            **over,
        }
        return self.client.post("/api/feedback/", body, format="json")

    def test_keeps_feedback(self):
        self.assertEqual(self.post(email="a@example.com").status_code, 201)
        fb = Feedback.objects.get()
        self.assertEqual(fb.path, "/questions/doubt/")
        self.assertEqual(fb.status, "new")

    def test_refuses_other_sites_and_languages(self):
        self.assertEqual(self.post(path="https://evil.test/").status_code, 400)
        self.assertEqual(self.post(path="//evil.test/").status_code, 400)
        self.assertEqual(self.post(language="xx").status_code, 400)
        self.assertEqual(self.post(message="  ").status_code, 400)
        self.assertFalse(Feedback.objects.exists())

    def test_bots_are_thanked_and_ignored(self):
        self.assertEqual(self.post(website="spam").status_code, 201)
        self.assertFalse(Feedback.objects.exists())
