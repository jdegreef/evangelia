from datetime import date
from io import StringIO

from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from content.models import Story, Topic, TopicTranslation

from .emails import render_digest
from .models import Delivery, Digest, Subscriber


@override_settings(NEWSLETTER_OPEN=True, SITE_URL="https://evangelia.life")
class SignupTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def subscribe(self, email="ana@example.com", language="es"):
        return self.client.post(
            "/api/newsletter/subscribe/",
            {"email": email, "language": language},
            format="json",
        )

    def test_subscribe_sends_a_confirmation_in_the_language(self):
        self.assertEqual(self.subscribe(" Ana@Example.com ").status_code, 202)
        subscriber = Subscriber.objects.get()
        self.assertEqual(subscriber.email, "ana@example.com")
        self.assertEqual(subscriber.status, "pending")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Confirma", mail.outbox[0].subject)
        self.assertIn(
            f"https://evangelia.life/es/newsletter/confirm/?token={subscriber.token}",
            mail.outbox[0].body,
        )

    def test_same_answer_for_a_confirmed_address_and_no_mail(self):
        Subscriber.objects.create(email="ana@example.com", status="confirmed")
        response = self.subscribe()
        self.assertEqual(response.status_code, 202)
        self.assertEqual(response.json(), {"code": "check_email"})
        self.assertEqual(len(mail.outbox), 0)

    def test_does_not_resend_within_minutes(self):
        self.subscribe()
        self.subscribe()
        self.assertEqual(len(mail.outbox), 1)

    def test_bad_email(self):
        self.assertEqual(self.subscribe("not-an-email").status_code, 400)

    @override_settings(NEWSLETTER_OPEN=False)
    def test_closed_until_mail_is_set_up(self):
        self.assertEqual(self.subscribe().status_code, 503)
        self.assertFalse(Subscriber.objects.exists())

    def test_confirm_and_one_click_unsubscribe(self):
        self.subscribe()
        token = Subscriber.objects.get().token
        r = self.client.post(
            "/api/newsletter/confirm/", {"token": token}, format="json"
        )
        self.assertEqual(r.json(), {"code": "confirmed", "language": "es"})
        self.assertEqual(Subscriber.objects.get().status, "confirmed")
        # A mail app's one-click unsubscribe: a form POST to the List-Unsubscribe URL.
        r = self.client.post(
            f"/api/newsletter/unsubscribe/?token={token}",
            "List-Unsubscribe=One-Click",
            content_type="application/x-www-form-urlencoded",
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Subscriber.objects.get().status, "unsubscribed")

    def test_bad_token(self):
        r = self.client.post("/api/newsletter/confirm/", {"token": "x"}, format="json")
        self.assertEqual(r.status_code, 404)


@override_settings(
    SITE_URL="https://evangelia.life", API_URL="https://api.evangelia.life"
)
class DigestTests(TestCase):
    def setUp(self):
        self.topic = Topic.objects.create(slug="resurrection")
        TopicTranslation.objects.create(
            topic=self.topic,
            language="en",
            name="Resurrection",
            question="Did Jesus rise from the dead?",
            summary="The evidence.",
        )
        self.story = Story.objects.create(
            slug="wales",
            language="en",
            title="Revival in Wales",
            body="x",
            category="conversion",
            status="published",
            published_at=timezone.now(),
        )
        self.digest = Digest.objects.create(
            send_on=date(2026, 1, 2),
            language="en",
            question=self.topic,
            story=self.story,
            verse="JHN.3.16",
            status="ready",
        )
        self.ana = Subscriber.objects.create(
            email="ana@example.com", status="confirmed"
        )
        Subscriber.objects.create(email="bo@example.com", status="pending")
        Subscriber.objects.create(email="cy@example.com", status="unsubscribed")
        Subscriber.objects.create(
            email="di@example.com", status="confirmed", language="es"
        )

    def test_render_has_question_story_verse_and_unsubscribe(self):
        email = render_digest(self.digest, self.ana)
        self.assertEqual(email["subject"], "Did Jesus rise from the dead?")
        for text in [
            "https://evangelia.life/questions/resurrection/",
            "https://evangelia.life/testimonies/wales/",
            "John 3:16",
            f"https://evangelia.life/newsletter/unsubscribe/?token={self.ana.token}",
        ]:
            self.assertIn(text, email["text"])
            self.assertIn(text, email["html"])

    def test_sends_once_to_confirmed_subscribers_in_the_language(self):
        call_command("send_digests", stdout=StringIO())
        self.assertEqual([m.to for m in mail.outbox], [["ana@example.com"]])
        self.assertEqual(
            mail.outbox[0].extra_headers["List-Unsubscribe"],
            f"<https://api.evangelia.life/api/newsletter/unsubscribe/?token={self.ana.token}>",
        )
        self.digest.refresh_from_db()
        self.assertEqual(self.digest.status, "sent")
        # A re-run sends nothing more.
        self.digest.status = "ready"
        self.digest.save()
        call_command("send_digests", stdout=StringIO())
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(Delivery.objects.count(), 1)

    def test_drafts_are_not_sent(self):
        self.digest.status = "draft"
        self.digest.save()
        call_command("send_digests", stdout=StringIO())
        self.assertEqual(len(mail.outbox), 0)

    def test_plan_drafts_unused_pieces(self):
        call_command("plan_digests", weeks=2, stdout=StringIO())
        drafts = Digest.objects.filter(status="draft", language="en").order_by(
            "send_on"
        )
        self.assertEqual(drafts.count(), 2)
        self.assertTrue(all(d.verse for d in drafts))
        self.assertNotEqual(drafts[0].verse, drafts[1].verse)
        self.assertEqual(
            Digest.objects.filter(status="draft", language="es").count(), 2
        )
