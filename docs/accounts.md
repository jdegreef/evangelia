# Accounts: signing in through Open Word Bible

Evangelia has no sign-in of its own. Readers use their Open Word Bible
account, exactly as on Logia, so one account works across Open Word Bible,
Logia and Evangelia.

1. "Sign in" goes to `openwordbible.org/handoff/?site=evangelia&to=<page>`,
   which signs the reader in there (email, password, Google or passkey) and
   asks them to continue to Evangelia.
2. Open Word Bible sends them back to `/signed-in/#code=…&to=…` with a
   single-use code that lasts five minutes. The code travels in the
   `#fragment`, which never reaches a server.
3. `/signed-in/` (`frontend/src/lib/auth.svelte.ts`) trades the code for an
   Open Word Bible API token (`POST api.openwordbible.org/api/auth/handoff/redeem`)
   and keeps it in `localStorage`.
4. The site sends the token to Evangelia's API as `Authorization: Bearer`.
   `backend/accounts/authentication.py` asks Open Word Bible's `GET /api/me`
   who it belongs to (with Evangelia's `X-OWB-Key`), caches the answer for five
   minutes, and keeps a local user row keyed by email for Evangelia's own data
   (course progress, saves).

## What Open Word Bible needs

In the open-word-bible repository, `backend/config/settings.py`:

```python
PARTNER_SITES = {
    "logia": os.environ.get("LOGIA_SITE_URL", "https://logia.faith").rstrip("/"),
    "evangelia": os.environ.get("EVANGELIA_SITE_URL", "https://evangelia.life").rstrip("/"),
}
```

That also adds evangelia.life to its CORS origins. Its API also needs a key
for Evangelia's server in `OWB_API_KEYS`; the same value goes in Evangelia's
`OWB_API_KEY`. Until both are done, "Sign in" on Evangelia ends at an Open
Word Bible error page, and the rest of the site works.

Editors are the Open Word Bible accounts listed in `ADMIN_EMAILS`.
