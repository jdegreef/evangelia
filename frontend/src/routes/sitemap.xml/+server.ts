import { listSitemapPages } from '$lib/api';
import { SITE_URL } from '$lib/config';
import { locales } from '$lib/paraglide/runtime';
import { isIndexed, sitemapXml } from '$lib/seo';

// Written once at build time, like every public page.
export const prerender = true;

// Section pages are listed in each language that has something written in it
// (an empty section is noindex, see Empty.svelte); pieces only in the
// languages they are written in (the API lists those).
const SECTIONS = [
	'/',
	'/courses/',
	'/plans/',
	'/presentations/',
	'/questions/',
	'/topics/',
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
	'/follow/',
	'/new/',
	'/prayer/',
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
	'/help/',
	'/privacy/',
	'/newsletter/'
];

export const GET = async ({ fetch }) => {
	// Only the languages open to search engines ($lib/seo INDEXED_LOCALES).
	const pieces = (await listSitemapPages(fetch))
		.map((p) => ({ ...p, languages: Object.fromEntries(Object.entries(p.languages).filter(([l]) => isIndexed(l))) }))
		.filter((p) => Object.keys(p.languages).length);
	// English when the API could not say (the build then still writes a sitemap).
	const written = new Set(pieces.length ? pieces.flatMap((p) => Object.keys(p.languages)) : ['en']);
	const withContent = Object.fromEntries(
		locales.filter((locale) => written.has(locale) && isIndexed(locale)).map((locale) => [locale, null])
	);
	const pages = [...SECTIONS.map((path) => ({ path, languages: withContent })), ...pieces];
	return new Response(sitemapXml(SITE_URL, pages), {
		headers: { 'Content-Type': 'application/xml; charset=utf-8' }
	});
};
