/**
 * Resources for sharing the faith (the API's /api/share/): gospel
 * presentations, conversation guides and the next steps for new believers,
 * plus the pure helpers behind their share tools.
 */
import { apiGet } from './api';

type Fetch = typeof fetch;

export type ResourceKind = 'presentation' | 'conversation' | 'next_steps' | 'verses';

export interface ResourceSummary {
	slug: string;
	kind: ResourceKind;
	title: string;
	summary: string;
	order: number;
}

export interface SharePassage {
	ref: string;
	verses: { verse: number; text: string }[];
}

export interface Resource extends ResourceSummary {
	language: string;
	intro: string;
	closing: string;
	share_text: string;
	updated_at: string;
	card: SharePassage | null;
	sections: { heading: string; body: string; passages: SharePassage[] }[];
	languages: string[];
}

/** The slug of the next-steps page, served at /next-steps/ rather than under /share/. */
export const NEXT_STEPS = 'next-steps';

export async function listResources(fetch: Fetch) {
	const data = await apiGet<{ results: ResourceSummary[] }>(fetch, 'share/');
	return data?.results ?? [];
}

export const getResource = (fetch: Fetch, slug: string) => apiGet<Resource>(fetch, `share/${slug}/`);

/** Where a resource lives on the site, before localizing. */
export const resourcePath = (r: Pick<ResourceSummary, 'slug' | 'kind'>) =>
	r.kind === 'next_steps' ? '/next-steps/' : r.kind === 'verses' ? `/verses/${r.slug}/` : `/share/${r.slug}/`;

/** A wa.me link that opens WhatsApp with the message and the page's link. */
export function whatsappUrl(text: string, url: string): string {
	const message = text ? `${text}\n${url}` : url;
	return `https://wa.me/?text=${encodeURIComponent(message)}`;
}

/** A passage's verses as one run of text. */
export const passageText = (p: SharePassage) =>
	p.verses
		.map((v) => v.text)
		.join(' ')
		.trim();

/**
 * Break text into lines no wider than `width`, as measured by `measure` (a
 * canvas's measureText in the browser). A word too long for a line gets a
 * line to itself.
 */
export function wrapLines(text: string, width: number, measure: (s: string) => number): string[] {
	const lines: string[] = [];
	let line = '';
	for (const word of text.split(/\s+/).filter(Boolean)) {
		const next = line ? `${line} ${word}` : word;
		if (line && measure(next) > width) {
			lines.push(line);
			line = word;
		} else {
			line = next;
		}
	}
	if (line) lines.push(line);
	return lines;
}
