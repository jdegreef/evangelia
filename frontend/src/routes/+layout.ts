import { getPassages } from '$lib/api';

// Public pages are prerendered to static HTML for search engines; their load
// functions call the API during the build.
export const prerender = true;
export const trailingSlash = 'always';

/** The footer's verse, Evangelia's reason for being (docs: CLAUDE.md, "Design"). */
const FOOTER_VERSE = '1PE.3.15';

export const load = async ({ fetch }) => {
	const [footerVerse] = await getPassages(fetch, [FOOTER_VERSE]);
	return { footerVerse: footerVerse ?? null };
};
