import { apiGet } from '$lib/api';
import { SITE_URL } from '$lib/config';
import { llmsTxt, type CatalogRow } from '$lib/llms';
import { locales } from '$lib/paraglide/runtime';

// Written once at build time, like the sitemap.
export const prerender = true;

const NAMES: Record<string, string> = { en: 'English', es: 'Español', pt: 'Português', fr: 'Français', id: 'Bahasa Indonesia', sw: 'Kiswahili' };

export const GET = async ({ fetch }) => {
	const byLanguage = await Promise.all(
		locales.map(async (code) => {
			const data = await apiGet<{ results: CatalogRow[] }>(fetch, 'search/catalog/', { language: code });
			return { code, name: NAMES[code] ?? code, rows: data?.results ?? [] };
		})
	);
	return new Response(llmsTxt(SITE_URL, byLanguage), {
		headers: { 'Content-Type': 'text/plain; charset=utf-8' }
	});
};
