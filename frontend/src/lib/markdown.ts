import { marked } from 'marked';
import { owbUrl } from './scripture';

/**
 * Markdown from the apologetics library, as HTML. Links are rewritten first:
 * `(owb:JHN.3.16)` goes to that passage on Open Word Bible, and a site path
 * such as `(/questions/did-jesus-rise/)` gets the reader's language prefix.
 * The text is written by the site's editors, so its HTML is trusted.
 */
export function renderMarkdown(source: string, locale: string, localize: (href: string) => string): string {
	const linked = source
		.replace(/\]\(owb:([1-3]?[A-Z]{2,3}\.[\d.-]+)\)/g, (_, ref) => `](${owbUrl(ref, locale)})`)
		.replace(/\]\((\/[^)\s]*)\)/g, (_, path) => `](${localize(path)})`);
	return marked.parse(linked, { async: false }) as string;
}
