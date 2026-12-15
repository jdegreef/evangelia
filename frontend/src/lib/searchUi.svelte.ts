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
