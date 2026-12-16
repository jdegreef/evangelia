/**
 * Which answers this reader has opened, kept on this device only (no
 * account, nothing sent): the Questions hub ticks them and shows a gentle
 * progress bar for each topic. Slugs are shared across languages, so an
 * answer read in one language counts in all of them.
 */
const KEY = 'evangelia.read-questions';
const LIMIT = 500;

export function parseRead(raw: string | null): string[] {
	try {
		const data = JSON.parse(raw ?? '[]');
		return Array.isArray(data) ? data.filter((s): s is string => typeof s === 'string').slice(-LIMIT) : [];
	} catch {
		return [];
	}
}

export function withRead(list: string[], slug: string): string[] {
	return [...list.filter((s) => s !== slug), slug].slice(-LIMIT);
}

export function readQuestions(): Set<string> {
	if (typeof localStorage === 'undefined') return new Set();
	return new Set(parseRead(localStorage.getItem(KEY)));
}

export function markQuestionRead(slug: string) {
	try {
		localStorage.setItem(KEY, JSON.stringify(withRead(parseRead(localStorage.getItem(KEY)), slug)));
	} catch {
		/* private mode: nothing is kept */
	}
}
