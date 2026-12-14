"""Sign-in is Open Word Bible's: Evangelia keeps no passwords.

A reader signs in on openwordbible.org, which hands them back to Evangelia's
/signed-in/ page with a single-use code; the page trades the code for an Open
Word Bible API token (the same hand-off Logia uses; see docs/accounts.md).
The site sends that token here as `Authorization: Bearer <token>`.

This class asks Open Word Bible's `GET /api/me` who the token belongs to,
caches the answer for OWB_TOKEN_CACHE_SECONDS, and maps the account to a local
Django user keyed by email, so Evangelia's own tables (progress, saves) can
point at it.

Lenient, like Ochorus and Open Word Bible: a missing, wrong or expired token,
or Open Word Bible being unreachable, makes the request anonymous rather than
failing it. Endpoints that need an account answer 401, which tells the site
to sign in again.
"""

import hashlib
import logging

import requests
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from rest_framework import authentication

log = logging.getLogger(__name__)

TIMEOUT_SECONDS = 5
NOBODY = ""  # cached for a token Open Word Bible refused


def _cache_key(token: str) -> str:
    return "owb-token:" + hashlib.sha256(token.encode()).hexdigest()


def owb_account(token: str) -> dict | None:
    """Open Word Bible's account for this token ({email, display_name, ...}), or None."""
    key = _cache_key(token)
    cached = cache.get(key)
    if cached is not None:
        return cached or None
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    if settings.OWB_API_KEY:
        headers["X-OWB-Key"] = settings.OWB_API_KEY
    try:
        response = requests.get(
            f"{settings.OWB_API_URL}/api/me", headers=headers, timeout=TIMEOUT_SECONDS
        )
    except requests.RequestException as exc:
        log.warning("Open Word Bible unreachable while checking a token: %s", exc)
        return None  # not cached: the next request tries again
    if response.status_code in (401, 403):
        cache.set(key, NOBODY, 60)
        return None
    if response.status_code != 200:
        log.warning("Open Word Bible answered %s to /api/me", response.status_code)
        return None
    try:
        account = response.json()
    except ValueError:
        return None
    if not isinstance(account, dict) or not account.get("email"):
        return None
    cache.set(key, account, settings.OWB_TOKEN_CACHE_SECONDS)
    return account


def local_user(account: dict):
    """The Django user for an Open Word Bible account, made on first sight."""
    email = str(account["email"]).strip().lower()
    name = str(account.get("display_name") or "")[:150]
    user, created = get_user_model().objects.get_or_create(
        username=email, defaults={"email": email, "first_name": name}
    )
    if not created and user.first_name != name:
        user.first_name = name
        user.save(update_fields=["first_name"])
    return user


class OwbTokenAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        parts = authentication.get_authorization_header(request).split()
        if len(parts) != 2 or parts[0].lower() != b"bearer":
            return None
        token = parts[1].decode("utf-8", "replace")
        account = owb_account(token)
        if account is None:
            return None
        user = local_user(account)
        if not user.is_active:
            return None
        return user, token

    def authenticate_header(self, request):
        return "Bearer"
