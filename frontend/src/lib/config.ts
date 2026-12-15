import { env } from '$env/dynamic/public';

const trim = (v: string | undefined, fallback: string) => (v || fallback).replace(/\/+$/, '');

/** The Django API. */
export const API_BASE_URL = trim(env.PUBLIC_API_BASE_URL, 'http://localhost:8000');
/** The public site, for share links, canonical links, hreflang, social cards and the sitemap. */
export const SITE_URL = trim(env.PUBLIC_SITE_URL, 'https://evangelia.life');
/** Open Word Bible owns sign-in (docs/accounts.md). */
export const OWB_SITE_URL = trim(env.PUBLIC_OWB_SITE_URL, 'https://openwordbible.org');
export const OWB_API_URL = trim(env.PUBLIC_OWB_API_URL, 'https://api.openwordbible.org');
/** Books and sermons live on Ochorus. */
export const OCHORUS_URL = trim(env.PUBLIC_OCHORUS_URL, 'https://ochorus.com');
/** Cloudflare Web Analytics site token: cookieless page counts. Unset, no analytics. */
export const CF_ANALYTICS_TOKEN = env.PUBLIC_CF_ANALYTICS_TOKEN ?? '';
/** Sister sites, linked from the footer. */
export const LOGIA_URL = trim(env.PUBLIC_LOGIA_URL, 'https://logia.faith');
