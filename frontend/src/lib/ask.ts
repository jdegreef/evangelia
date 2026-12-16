import { marked } from 'marked';
import { API_BASE_URL } from './config';
import { owbUrl } from './scripture';

/** One page Ask Evangelia drew on: a site page, or an Open Word Bible passage (`ref`). */
export interface AskSource {
	n: number;
	kind: string;
	title: string;
	path: string;
	ref?: string;
}

export interface AskAnswer {
	answer: string;
	sources: AskSource[];
	outcome: 'answered' | 'no_sources' | 'declined';
}

/** What went wrong: the API's 503 `code` (off, daily, monthly, error), `busy` (429), or `network`. */
export type AskError = 'off' | 'daily' | 'monthly' | 'error' | 'busy' | 'bad' | 'network';

let status: Promise<boolean> | null = null;

/**
 * Whether Ask Evangelia is on (the API has its key). Asked once per visit; the
 * site is prerendered, so every way in to the assistant checks this in the browser.
 */
export function askEnabled(): Promise<boolean> {
	status ??= fetch(`${API_BASE_URL}/api/ask/`)
		.then((r) => (r.ok ? r.json() : { enabled: false }))
		.then((d: { enabled?: boolean }) => Boolean(d.enabled))
		.catch(() => false);
	return status;
}

export async function ask(question: string, language: string): Promise<AskAnswer | AskError> {
	let response: Response;
	try {
		response = await fetch(`${API_BASE_URL}/api/ask/`, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ question, language })
		});
	} catch {
		return 'network';
	}
	if (response.ok) return (await response.json()) as AskAnswer;
	if (response.status === 429) return 'busy';
	if (response.status === 400) return 'bad';
	const data = (await response.json().catch(() => ({}))) as { code?: AskError };
	return data.code ?? 'error';
}

/**
 * The assistant's answer as HTML. The API has already escaped any HTML and kept
 * only Scripture links and links to the pages it cites; here `owb:` links go to
 * Open Word Bible, site paths get the reader's language, and the numbered
 * citations ("[1]") become small superscript links. GFM is off so that a bare
 * web address in the text never becomes a link.
 */
export function renderAnswer(source: string, locale: string, localize: (href: string) => string): string {
	const linked = source
		.replace(/\]\(owb:([1-3]?[A-Z]{2,3}\.[\d.-]+)\)/g, (_, ref) => `](${owbUrl(ref, locale)})`)
		.replace(/\]\((\/[^)\s]*)\)/g, (_, path) => `](${localize(path)})`);
	const html = marked.parse(linked, { async: false, gfm: false }) as string;
	return html.replace(/<a href="([^"]+)">\[(\d+)\]<\/a>/g, '<sup class="cite"><a href="$1">$2</a></sup>');
}

/** Where a source links: its page on this site, or its passage on Open Word Bible. */
export function sourceHref(source: AskSource, locale: string, localize: (href: string) => string): string {
	return source.ref ? owbUrl(source.ref, locale) : localize(source.path);
}
