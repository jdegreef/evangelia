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

## 4. Keeping the site in step with the API

The site is prerendered from `api.evangelia.life` when it builds.

- Before `vite build`, `frontend/scripts/check-api.mjs` waits (up to about
  five minutes) for the API to answer with content. If it never does, the
  build fails and Render keeps the last good version live, so the site is
  never replaced by empty pages.
- Render rebuilds `evangelia-web` by itself only when `frontend/` changes. So
  that new seed content (questions, courses, share guides) reaches the site,
  the API's release command calls `evangelia-web`'s deploy hook: copy it from
  Render → evangelia-web → Settings → Deploy Hook into `WEB_DEPLOY_HOOK_URL`
  on `evangelia-api`.

### When the site shows no content

1. Open `https://api.evangelia.life/api/health/`. It should say `{"ok": true}`.
   If the name does not resolve, the Cloudflare CNAME `api` →
   `evangelia-api.onrender.com` is missing (step 3), or the custom domain is not
   yet verified on Render (step 2).
2. If the API answers, look at `evangelia-api`'s latest deploy log for the
   release command (`load_apologetics`, `load_learning_seed`…).
3. Then Render → evangelia-web → Manual Deploy → Deploy latest commit.

### When inner pages arrive blank

A page that is empty until JavaScript runs (view source on
`https://evangelia.life/courses/`) means Render is answering with the fallback
page instead of the prerendered one. Render applies a `/*` rewrite even where
`courses/index.html` exists, so `evangelia-web` must have none:
Render → evangelia-web → Redirects/Rewrites → delete `/*` → `/200.html`.
A blueprint sync adds and changes rules but never deletes one, so leaving it
out of `render.yaml` is not enough. The build still writes `200.html` (a copy
of `404.html`) so that the site keeps working while that rule exists; once it
is deleted the copy can go from the `build` script.

## 5. Open Word Bible

Sign-in needs Evangelia registered as a partner site on Open Word Bible
(docs/accounts.md).
