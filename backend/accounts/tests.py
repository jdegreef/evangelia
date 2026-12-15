from unittest import mock

from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from accounts.authentication import owb_account


def owb_response(status, body=None):
    response = mock.Mock(status_code=status)
    response.json.return_value = body or {}
    return response


@override_settings(
    OWB_API_URL="https://owb.test", OWB_API_KEY="k", ADMIN_EMAILS=["editor@example.org"]
)
class OwbSignInTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    @mock.patch("accounts.authentication.requests.get")
    def test_a_token_open_word_bible_accepts_signs_the_reader_in(self, get):
        get.return_value = owb_response(
            200, {"email": "Grace@Example.org", "display_name": "Grace"}
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer abc")
        response = self.client.get("/api/me/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "email": "grace@example.org",
                "display_name": "Grace",
                "is_editor": False,
                "is_staff": False,
            },
        )
        url = get.call_args.args[0]
        headers = get.call_args.kwargs["headers"]
        self.assertEqual(url, "https://owb.test/api/me")
        self.assertEqual(headers["Authorization"], "Bearer abc")
        self.assertEqual(headers["X-OWB-Key"], "k")

    @mock.patch("accounts.authentication.requests.get")
    def test_the_answer_is_cached(self, get):
        get.return_value = owb_response(200, {"email": "a@example.org"})
        owb_account("abc")
        owb_account("abc")
        self.assertEqual(get.call_count, 1)

    @mock.patch("accounts.authentication.requests.get")
    def test_a_refused_token_is_anonymous_not_an_error(self, get):
        get.return_value = owb_response(401)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer stale")
        self.assertEqual(self.client.get("/api/me/").status_code, 401)
        self.assertEqual(self.client.get("/api/content/articles/").status_code, 200)

    @mock.patch("accounts.authentication.requests.get")
    def test_open_word_bible_down_leaves_public_reading_working(self, get):
        import requests

        get.side_effect = requests.ConnectionError("down")
        self.client.credentials(HTTP_AUTHORIZATION="Bearer abc")
        self.assertEqual(self.client.get("/api/content/articles/").status_code, 200)

    @mock.patch("accounts.authentication.requests.get")
    def test_editors_come_from_admin_emails(self, get):
        get.return_value = owb_response(200, {"email": "editor@example.org"})
        self.client.credentials(HTTP_AUTHORIZATION="Bearer abc")
        self.assertTrue(self.client.get("/api/me/").json()["is_editor"])
