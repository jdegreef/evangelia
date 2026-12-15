# The weekly email

One question, one true story and one verse, in each language, every Friday.
The code is in `backend/newsletter/`; the signup form is in the site's footer
and at `/newsletter/`.

## How it works

1. Someone enters their email. The API (`POST /api/newsletter/subscribe/`)
   sends a confirmation link and answers the same way whether or not the
   address is already on the list. Ten signups an hour from one IP address at most.
2. The link opens `/newsletter/confirm/?token=…` on the site, which confirms
   them. Nobody gets the email without confirming (double opt-in).
3. Every email has an unsubscribe link (`/newsletter/unsubscribe/?token=…`)
   and a `List-Unsubscribe` header, so Gmail and Apple Mail show their own
   one-click unsubscribe button (RFC 8058), as bulk senders must.

## Each week

1. `python manage.py plan_digests --weeks 4` drafts the coming weeks' emails
   in every language: a question and a story not sent before, and a verse from
   a rotation (`plan_digests.py`). Or add a Digest by hand in the admin.
2. An editor opens **Weekly email → Digests** in the admin, checks or changes
   the question, story, verse, subject and intro, opens **Preview**, and uses
   **Mark ready to send**.
3. `python manage.py send_digests` sends every ready digest that is due to
   each confirmed subscriber in its language. It records each delivery, so
   running it twice never sends twice. Run it from a Render cron job on
   Friday mornings:

   ```yaml
   - name: evangelia-weekly-email
     type: cron
     runtime: docker
     rootDir: backend
     dockerfilePath: ./Dockerfile
     schedule: "0 13 * * 5" # Fridays 13:00 UTC (7:00 in Costa Rica)
     dockerCommand: uv run python manage.py send_digests
   ```

   (with the same database and email variables as the API). It is not in
   `render.yaml` yet, because it is a paid Render service and there is nothing
   to send until the email service is chosen.

## Email service

The same service as Open Word Bible: **Resend**, over plain SMTP (James chose
this, 2026-12-15). Set on `evangelia-api` in Render, copying the values from
Open Word Bible's `owb-api` service:

| Variable | Value |
|---|---|
| `EMAIL_HOST` | `smtp.resend.com` |
| `EMAIL_PORT` | `587` (the default; `465` switches to SSL) |
| `EMAIL_HOST_USER` | `resend` |
| `EMAIL_HOST_PASSWORD` | the Resend API key |
| `DEFAULT_FROM_EMAIL` | `Evangelia <hello@evangelia.life>` |

In Resend, add `evangelia.life` as a sending domain and put the SPF, DKIM and
DMARC records it shows in Cloudflare DNS, or mail from hello@evangelia.life
will be refused.

Until `EMAIL_HOST` is set, signups answer "opening soon" (code `closed`), so
nobody is left waiting for an email that will never come. Any other SMTP
service works the same way.
