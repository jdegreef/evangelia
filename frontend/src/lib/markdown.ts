import { marked } from 'marked';
import { formatRef, isRef, owbUrl } from './scripture';

/**
 * Markdown from the apologetics library, as HTML. Links are rewritten first:
 * `(owb:JHN.3.16)` goes to that passage on Open Word Bible, and a site path
 * such as `(/questions/did-jesus-rise/)` gets the reader's language prefix. A
 * bare reference, as articles and guides write them (`(MAT.28.18-20)`), becomes
 * a link reading "Matthew 28:18–20".
 * The text is written by the site's editors, so its HTML is trusted.
 */
export function renderMarkdown(source: string, locale: string, localize: (href: string) => string): string {
	const linked = source
		.replace(/(?<![\w:./]|\]\()[1-3]?[A-Z]{2,3}\.\d+(?:\.\d+(?:-\d+)?)?(?![\w/])/g, (ref) =>
			isRef(ref) ? `[${formatRef(ref, locale)}](${owbUrl(ref, locale)})` : ref
		)
		.replace(/\]\(owb:([1-3]?[A-Z]{2,3}\.[\d.-]+)\)/g, (_, ref) => `](${owbUrl(ref, locale)})`)
		// A picture's file (/maps/…svg) is the same at one address in every language.
		.replace(/\]\((\/[^)\s]*)\)/g, (_, path) => `](${/\.\w+$/.test(path) ? path : localize(path)})`);
	return marked.parse(linked, { async: false }) as string;
}

/** The heading of an answer's last section, in the languages that have one. */
const FRIEND = /^## (How to say this to a friend|Cómo decírselo a un amigo|Como dizer isso a um amigo)\s*$/m;

/** An answer's "How to say this to a friend" section, for its one-page print. */
export function friendSection(body: string): { title: string; text: string } | null {
	const found = FRIEND.exec(body);
	if (!found) return null;
	const rest = body.slice(found.index + found[0].length);
	return { title: found[1], text: rest.split(/^## /m)[0].trim() };
}

/** A heading's anchor: its words, lower case, joined by hyphens. */
export function slugify(text: string): string {
	return text
		.replace(/<[^>]+>/g, '')
		.replace(/&[a-z#0-9]+;/gi, '')
		.normalize('NFD')
		.replace(/[̀-ͯ]/g, '')
		.toLowerCase()
		.replace(/[^a-z0-9]+/g, '-')
		.replace(/^-|-$/g, '');
}

/**
 * Sections within an answer: its headings move down `shift` levels (one, so
 * they sit under the page's own "The longer answer"; none for an article whose
 * text follows its title), and each gets an anchor for the page's "On this
 * page" links.
 */
export function nestHeadings(html: string, shift = 1): string {
	const used = new Set<string>();
	return html.replace(/<h([1-5])>([\s\S]*?)<\/h\1>/g, (_, level: string, inner: string) => {
		const next = Number(level) + shift;
		let id = slugify(inner) || 'section';
		for (let n = 2; used.has(id); n++) id = `${slugify(inner) || 'section'}-${n}`;
		used.add(id);
		return `<h${next} id="${id}">${inner}</h${next}>`;
	});
}

/** The anchored sections of HTML from nestHeadings, top level only. */
export function sectionsOf(html: string): { id: string; title: string }[] {
	const top = html.match(/<h(\d) id="/)?.[1];
	if (!top) return [];
	const re = new RegExp(`<h${top} id="([^"]+)">([\\s\\S]*?)</h${top}>`, 'g');
	return [...html.matchAll(re)].map(([, id, inner]) => ({
		id,
		title: inner
			.replace(/<[^>]+>/g, '')
			.replace(/&amp;/g, '&')
			.replace(/&quot;/g, '"')
			.replace(/&#39;/g, "'")
			.trim()
	}));
}
