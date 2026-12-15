/**
 * Saved pages, kept on this device only (localStorage), with no account, as
 * Ochorus's favorites and Logia's Saved page: Questions, testimonies,
 * articles and resources a reader wants to come back to or send on.
 */

export interface SavedItem {
	/** The localized path, the key. */
	path: string;
	title: string;
	/** The section, from the path ("questions", "testimonies"…). */
	section: string;
	saved: string;
}

const KEY = 'evangelia.saved';

export const saved = $state<{ items: SavedItem[]; loaded: boolean }>({ items: [], loaded: false });

/** Parse the stored list, dropping anything malformed. */
export function parseSaved(raw: string | null): SavedItem[] {
	try {
		const list = JSON.parse(raw ?? '[]');
		if (!Array.isArray(list)) return [];
		return list.filter(
			(i) => i && typeof i.path === 'string' && i.path.startsWith('/') && !i.path.startsWith('//') && typeof i.title === 'string'
		);
	} catch {
		return [];
	}
}

/** The section of a localized path: "/es/questions/x/" → "questions". */
export function sectionOf(path: string): string {
	const parts = path.split('/').filter(Boolean);
	if (parts.length > 1 && /^[a-z]{2}$/.test(parts[0])) parts.shift();
	return parts[0] ?? '';
}

export function loadSaved() {
	if (saved.loaded || typeof localStorage === 'undefined') return;
	try {
		saved.items = parseSaved(localStorage.getItem(KEY));
	} catch {
		saved.items = [];
	}
	saved.loaded = true;
	addEventListener('storage', (e) => {
		if (e.key === KEY) saved.items = parseSaved(e.newValue);
	});
}

function store() {
	try {
		localStorage.setItem(KEY, JSON.stringify(saved.items));
	} catch {
		/* private mode or full: the list lives for this visit */
	}
}

export const isSaved = (path: string) => saved.items.some((i) => i.path === path);

export function toggleSaved(path: string, title: string) {
	loadSaved();
	if (isSaved(path)) saved.items = saved.items.filter((i) => i.path !== path);
	else saved.items = [{ path, title, section: sectionOf(path), saved: new Date().toISOString() }, ...saved.items];
	store();
}

export function removeSaved(path: string) {
	saved.items = saved.items.filter((i) => i.path !== path);
	store();
}
