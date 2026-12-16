import { apiGet, getPassages } from '$lib/api';
import { CONTENT_SECTIONS, emptyFrom, type ContentSection } from '$lib/menu';
import { getLocale } from '$lib/paraglide/runtime';

// Public pages are prerendered to static HTML for search engines; their load
// functions call the API during the build.
export const prerender = true;
export const trailingSlash = 'always';

/** The footer's verse, Evangelia's reason for being (docs: CLAUDE.md, "Design"). */
const FOOTER_VERSE = '1PE.3.15';

// Which content sections are empty, asked once per language for the whole
// build (every prerendered page runs this load), so the menu and the footer
// can leave out sections with nothing in them yet ($lib/menu).
const emptyCache = new Map<string, Promise<ContentSection[]>>();
function emptySections(fetch: typeof globalThis.fetch): Promise<ContentSection[]> {
	const locale = getLocale();
	let pending = emptyCache.get(locale);
	if (!pending) {
		pending = Promise.all(
			CONTENT_SECTIONS.map((kind) => apiGet<{ results?: unknown[] }>(fetch, `content/${kind}/`))
		).then((answers) => {
			// A round with a failed request is not kept, so the next page asks again.
			if (answers.includes(null)) emptyCache.delete(locale);
			return emptyFrom(Object.fromEntries(CONTENT_SECTIONS.map((k, i) => [k, answers[i]])));
		});
		emptyCache.set(locale, pending);
	}
	return pending;
}

export const load = async ({ fetch }) => {
	const [[footerVerse], empty] = await Promise.all([getPassages(fetch, [FOOTER_VERSE]), emptySections(fetch)]);
	return { footerVerse: footerVerse ?? null, empty };
};
