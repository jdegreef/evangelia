# Deploying evangelia.life

Render runs the API, its Postgres database and the static site
(`render.yaml`). Cloudflare, where evangelia.life is registered, sits in front
of both: DNS, HTTPS, caching and protection.

## 1. Render

1. Render → New → Blueprint → this repository. It creates `evangelia-db`
   (Postgres, basic-256mb), `evangelia-api` (Docker, starter) and
   `evangelia-web` (static).
2. Fill in `OWB_API_KEY` and `ADMIN_EMAILS` on `evangelia-api`.
3. After the first deploy, make an admin login for `/admin/`:
   Render → evangelia-api → Shell → `uv run python manage.py createsuperuser`.

## 2. Custom domains on Render

- `evangelia-web`: add `evangelia.life` and `www.evangelia.life`.
- `evangelia-api`: add `api.evangelia.life`.

Render shows the DNS records and a verification step for each.

## 3. Cloudflare (evangelia.life zone)

1. DNS: CNAME `evangelia.life` (flattened) and `www` to the `evangelia-web`
   onrender.com host; CNAME `api` to the `evangelia-api` onrender.com host.
   Leave them **DNS only (grey)** until Render has verified the domains and
   issued certificates, then switch them to **Proxied (orange)**.
2. SSL/TLS mode: **Full (strict)**. Never Flexible.
3. Redirect `www.evangelia.life` to `evangelia.life` (Rules → Redirect Rules).
4. Caching: static files under `/_app/immutable/` are already sent with a
   one-year cache header. A cache rule for `api.evangelia.life/api/content/*`
   and `/api/scripture/*` (GET only) can come once there is traffic; see
   Ochorus's `docs/egress-cloudflare.md` for the tested setup.
5. Security → WAF: a rate limit on `api.evangelia.life/api/` (for example
   200 requests a minute per IP) as on Ochorus.

Later, as on Open Word Bible (`docs/cloudflare.md` there), the static site can
move from Render to Cloudflare Workers static assets, deployed by CI, which
removes Render's bandwidth charge altogether.

## 4. Open Word Bible

Sign-in needs Evangelia registered as a partner site on Open Word Bible
(docs/accounts.md).
