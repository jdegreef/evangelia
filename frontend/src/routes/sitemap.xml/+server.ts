import { listSitemapPages } from '$lib/api';
import { SITE_URL } from '$lib/config';
import { locales } from '$lib/paraglide/runtime';
import { sitemapXml } from '$lib/seo';

// Written once at build time, like every public page.
export const prerender = true;

// Section pages exist in every language; pieces only in the languages they
// are written in (the API lists those).
const SECTIONS = [
	'/',
	'/questions/',
	'/questions/ask/',
	'/why-i-believe/',
	'/compare/',
	'/evidence/',
	'/glossary/',
	'/testimonies/',
	'/testimonies/share/',
	'/testimonies/share/church/',
	'/share/',
	'/verses/',
	'/new/',
	'/prayer/',
	'/prayer-wall/',
	'/share/daily/',
	'/share/verse-cards/',
	'/churches/',
	'/for/',
	'/for/skeptics/',
	'/for/muslim-friends/',
	'/for/youth-leaders/',
	'/for/parents/',
	'/for/disciplers/',
	'/articles/',
	'/guides/',
	'/library/',
	'/about/',
	'/newsletter/'
];

export const GET = async ({ fetch }) => {
	const everywhere = Object.fromEntries(locales.map((locale) => [locale, null]));
	const pages = [...SECTIONS.map((path) => ({ path, languages: everywhere })), ...(await listSitemapPages(fetch))];
	return new Response(sitemapXml(SITE_URL, pages), {
		headers: { 'Content-Type': 'application/xml; charset=utf-8' }
	});
};
