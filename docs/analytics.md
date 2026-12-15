# Analytics

Evangelia counts visits with **Cloudflare Web Analytics**: free, no cookies,
no personal data, so no cookie banner is needed. It works whether or not
Cloudflare proxies the site.

1. In Cloudflare: **Analytics & Logs → Web Analytics → Add a site**, enter
   `evangelia.life`, and choose the JavaScript snippet (not automatic setup).
2. Copy the `token` from the snippet.
3. In Render, set `PUBLIC_CF_ANALYTICS_TOKEN` on `evangelia-web` and redeploy.
   The layout adds the beacon only when the token is set
   (`frontend/src/routes/+layout.svelte`).
