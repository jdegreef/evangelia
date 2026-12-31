from unittest import mock

from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from .models import ContactRequest


@override_settings(
    CONNECT_OPEN=True,
    CONNECT_EMAILS=["replies@example.com"],
    CONNECT_LANGUAGES=["en", "es"],
)
class ConnectTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def post(self, **over):
        body = {
            "about": "decided",
            "name": "Ana",
            "email": "ana@example.com",
            "message": "I prayed today.",
            "language": "es",
            "consent": True,
            **over,
        }
        return self.client.post("/api/connect/", body, format="json")

    def test_keeps_it_and_emails_the_people_who_reply(self):
        self.assertEqual(self.post().status_code, 201)
        contact = ContactRequest.objects.get()
        self.assertEqual(contact.status, "new")
        self.assertIsNotNone(contact.notified_at)
        [sent] = mail.outbox
        self.assertEqual(sent.to, ["replies@example.com"])
        self.assertEqual(sent.reply_to, ["ana@example.com"])
        self.assertIn("I prayed today.", sent.body)
        self.assertNotIn("Ana", sent.subject)

    def test_says_where_it_is_open(self):
        found = self.client.get("/api/connect/").json()
        self.assertEqual(found, {"languages": ["en", "es"]})

    def test_a_language_nobody_replies_in_is_closed(self):
        self.assertEqual(self.post(language="fr").status_code, 503)
        self.assertFalse(ContactRequest.objects.exists())

    @override_settings(CONNECT_OPEN=False)
    def test_closed_until_someone_is_in_place(self):
        self.assertEqual(self.client.get("/api/connect/").json(), {"languages": []})
        self.assertEqual(self.post().json(), {"code": "closed"})
        self.assertFalse(ContactRequest.objects.exists())

    def test_needs_consent_a_name_and_an_address(self):
        for over in ({"consent": False}, {"name": " "}, {"email": "no"}):
            self.assertEqual(self.post(**over).status_code, 400, over)
        self.assertFalse(ContactRequest.objects.exists())

    def test_bots_are_thanked_and_ignored(self):
        self.assertEqual(self.post(website="spam").status_code, 201)
        self.assertFalse(ContactRequest.objects.exists())
        self.assertEqual(mail.outbox, [])

    def test_a_failed_email_keeps_the_request_and_logs_nothing_private(self):
        with (
            mock.patch("connect.emails.EmailMessage.send", side_effect=OSError("ana@")),
            self.assertLogs("connect.emails", "ERROR") as logs,
        ):
            self.assertEqual(self.post().status_code, 201)
        self.assertIsNone(ContactRequest.objects.get().notified_at)
        self.assertNotIn("ana", " ".join(logs.output).lower())
