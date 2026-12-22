import { apiGet } from '$lib/api';
import { LANGUAGE_NAMES } from '$lib/languages';
import { SITE_URL } from '$lib/config';
import { llmsTxt, type CatalogRow } from '$lib/llms';
import { isIndexed } from '$lib/seo';
import { locales } from '$lib/paraglide/runtime';

// Written once at build time, like the sitemap.
export const prerender = true;

const NAMES = LANGUAGE_NAMES;

export const GET = async ({ fetch }) => {
	const byLanguage = await Promise.all(
		// Only the languages open to search engines and answer engines.
		locales.filter(isIndexed).map(async (code) => {
			const data = await apiGet<{ results: CatalogRow[] }>(fetch, 'search/catalog/', {
				language: code
			});
			return { code, name: NAMES[code] ?? code, rows: data?.results ?? [] };
		})
	);
	return new Response(llmsTxt(SITE_URL, byLanguage), {
		headers: { 'Content-Type': 'text/plain; charset=utf-8' }
	});
};
