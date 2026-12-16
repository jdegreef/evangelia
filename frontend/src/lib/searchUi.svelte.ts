/** The site-wide search pop-up: open from the header button, Ctrl/⌘-K, "/" or a /search/?q= link. */
export const searchUi = $state({ open: false, query: '' });

export function openSearch(query = '') {
	if (query) searchUi.query = query;
	searchUi.open = true;
}

export function closeSearch() {
	searchUi.open = false;
}

/** Whether a key press should open search: Ctrl/⌘-K anywhere, "/" when not typing. */
export function isSearchShortcut(event: KeyboardEvent): boolean {
	if ((event.metaKey || event.ctrlKey) && !event.altKey && event.key.toLowerCase() === 'k') return true;
	if (event.key !== '/' || event.metaKey || event.ctrlKey || event.altKey) return false;
	const target = event.target as HTMLElement | null;
	if (!target) return true;
	const tag = target.tagName;
	return !(tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || target.isContentEditable);
}

export interface Hit {
	kind: string;
	title: string;
	summary?: string;
	href: string;
	external?: boolean;
}

/** Results grouped by kind, groups in the order their best result ranked. */
export function groupHits(hits: Hit[]): { kind: string; hits: Hit[] }[] {
	const groups = new Map<string, Hit[]>();
	for (const hit of hits) {
		if (!groups.has(hit.kind)) groups.set(hit.kind, []);
		groups.get(hit.kind)!.push(hit);
	}
	return [...groups].map(([kind, hits]) => ({ kind, hits }));
}

/**
 * Text split around the words of a query, for marking matches: words of two
 * letters or more, matched without regard to case or accents.
 */
export function highlight(text: string, query: string): { text: string; hit: boolean }[] {
	const fold = (s: string) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
	const words = [...new Set(fold(query).split(/[^\p{L}\p{N}]+/u).filter((w) => w.length >= 2))];
	if (!words.length || !text) return [{ text, hit: false }];
	// Fold letter by letter so positions in the folded text match the original.
	const chars = [...text];
	const folded = chars.map((c) => fold(c) || c);
	const flat = folded.join('');
	const starts: number[] = [];
	let pos = 0;
	for (const f of folded) {
		starts.push(pos);
		pos += f.length;
	}
	const marked = new Array(chars.length).fill(false);
	for (const word of words) {
		for (let i = flat.indexOf(word); i !== -1; i = flat.indexOf(word, i + 1)) {
			for (let k = 0; k < chars.length; k++) if (starts[k] >= i && starts[k] < i + word.length) marked[k] = true;
		}
	}
	const out: { text: string; hit: boolean }[] = [];
	chars.forEach((c, k) => {
		const last = out[out.length - 1];
		if (last && last.hit === marked[k]) last.text += c;
		else out.push({ text: c, hit: marked[k] });
	});
	return out;
}

const RECENT_KEY = 'evangelia.recent-searches';

/** The last few searches on this device, newest first. */
export function readRecent(): string[] {
	try {
		const list = JSON.parse(localStorage.getItem(RECENT_KEY) ?? '[]');
		return Array.isArray(list) ? list.filter((q) => typeof q === 'string' && q.trim()).slice(0, 5) : [];
	} catch {
		return [];
	}
}

export function addRecent(list: string[], query: string): string[] {
	const q = query.trim();
	if (!q) return list;
	return [q, ...list.filter((x) => x.toLowerCase() !== q.toLowerCase())].slice(0, 5);
}

export function storeRecent(list: string[]) {
	try {
		localStorage.setItem(RECENT_KEY, JSON.stringify(list));
	} catch {
		/* private mode */
	}
}

/** Whether every word of the query appears in the text, ignoring case and accents. */
export function matchesAll(text: string, query: string): boolean {
	const fold = (s: string) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
	const hay = fold(text);
	return fold(query)
		.split(/\s+/)
		.filter(Boolean)
		.every((word) => hay.includes(word));
}
