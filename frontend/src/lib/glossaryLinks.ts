/**
 * Glossary terms linked where a page first uses them: "atonement" in an
 * answer becomes a link to /glossary/#atonement. Readers get the word
 * explained, and search engines see the glossary tied into every answer.
 *
 * Works on the Markdown before it is rendered, and leaves alone headings,
 * quotations (Scripture is quoted in blockquotes), code, and the words of
 * existing links. Each term is linked once, and a page gets at most
 * MAX_LINKS of them, so the text never turns into a sea of links.
 */
import { apiGet } from './api';
import { getLocale } from './paraglide/runtime';

export const MAX_LINKS = 4;

export interface GlossaryTerm {
	slug: string;
	title: string;
}

// A term in a script that spaces its words must match whole words; in
// Chinese or Japanese any match counts.
const SPACED = /^[\p{Script=Latin}\p{Script=Cyrillic}\p{Script=Greek}\p{Script=Devanagari}\p{Script=Arabic}\s'’-]+$/u;
const escape = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

function pattern(term: string) {
	const word = escape(term).replace(/\s+/g, '\\s+');
	return SPACED.test(term)
		? new RegExp(`(?<![\\p{L}\\p{N}])${word}(?![\\p{L}\\p{N}])`, 'iu')
		: new RegExp(word, 'iu');
}

// Inline pieces never touched: links and images (with their text), inline
// code, autolinks and bare URLs, and footnote-style references.
const PROTECTED = /!?\[[^\]]*\]\([^)]*\)|`[^`]*`|<[^>]+>|https?:\/\/\S+|\{#[^}]*\}/g;

/**
 * Link glossary terms in `markdown`. `seen` carries the terms already linked
 * on the page (pass the same set for each part of a page) and is updated.
 */
export function linkTerms(
	markdown: string,
	terms: GlossaryTerm[],
	href: (slug: string) => string,
	seen: Set<string> = new Set()
): string {
	// Longer terms first, so "Holy Spirit" wins over "Spirit".
	const todo = [...terms].sort((a, b) => b.title.length - a.title.length).map((t) => ({ ...t, re: pattern(t.title) }));
	let fence = false;
	return markdown
		.split('\n')
		.map((line) => {
			if (/^\s*(```|~~~)/.test(line)) fence = !fence;
			if (fence || /^\s*(#|>|```|~~~)/.test(line) || seen.size >= MAX_LINKS) return line;
			// Split the line into protected pieces and plain text, and link only in the text.
			const parts: { text: string; plain: boolean }[] = [];
			let last = 0;
			for (const match of line.matchAll(PROTECTED)) {
				parts.push({ text: line.slice(last, match.index), plain: true }, { text: match[0], plain: false });
				last = match.index! + match[0].length;
			}
			parts.push({ text: line.slice(last), plain: true });
			for (const term of todo) {
				if (seen.has(term.slug) || seen.size >= MAX_LINKS) continue;
				for (const part of parts) {
					if (!part.plain) continue;
					const found = term.re.exec(part.text);
					if (!found) continue;
					const i = found.index;
					const link = `[${found[0]}](${href(term.slug)})`;
					// The linked words become protected, so no other term links inside them.
					const before = { text: part.text.slice(0, i), plain: true };
					const after = { text: part.text.slice(i + found[0].length), plain: true };
					parts.splice(parts.indexOf(part), 1, before, { text: link, plain: false }, after);
					seen.add(term.slug);
					break;
				}
			}
			return parts.map((p) => p.text).join('');
		})
		.join('\n');
}

// The glossary, asked once per language for the whole build.
const cache = new Map<string, Promise<GlossaryTerm[]>>();
export function glossaryTerms(fetch: typeof globalThis.fetch): Promise<GlossaryTerm[]> {
	const locale = getLocale();
	let pending = cache.get(locale);
	if (!pending) {
		pending = apiGet<{ results: GlossaryTerm[] }>(fetch, 'apologetics/glossary/').then((data) => {
			if (!data) cache.delete(locale);
			return (data?.results ?? []).map(({ slug, title }) => ({ slug, title }));
		});
		cache.set(locale, pending);
	}
	return pending;
}
