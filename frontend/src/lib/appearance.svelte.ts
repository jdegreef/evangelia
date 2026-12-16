/**
 * The appearance store: what the reader chose ($lib/appearance), applied to
 * <html> and kept on this device. The root layout calls `initAppearance` once;
 * the header's Aa panel and the /settings/ page both drive `setAppearance`.
 */
import {
	attributes,
	chromeColour,
	DEFAULTS,
	parseAppearance,
	resolveTheme,
	STORAGE_KEY,
	type Appearance,
	type AppliedTheme
} from './appearance';

export const appearance = $state<Appearance & { applied: AppliedTheme; ready: boolean }>({
	...DEFAULTS,
	applied: 'light',
	ready: false
});

let media: MediaQueryList | null = null;

function deviceDark(): boolean {
	return !!media?.matches;
}

function current(): Appearance {
	const { theme, palette, font, size, leading, motion } = appearance;
	return { theme, palette, font, size, leading, motion };
}

function apply() {
	if (typeof document === 'undefined') return;
	const root = document.documentElement;
	const a = current();
	for (const [name, value] of Object.entries(attributes(a, deviceDark()))) {
		if (value === null) root.removeAttribute(name);
		else root.setAttribute(name, value);
	}
	appearance.applied = resolveTheme(a.theme, deviceDark());
	// Reduced motion: stop the reveal animations already set up ($lib/reveal).
	if (a.motion === 'reduce') root.classList.remove('motion');
	// The browser's own bar: an explicit choice must win over the
	// media-scoped pair app.html ships for the first paint.
	const colour = chromeColour(a, deviceDark());
	for (const meta of document.querySelectorAll('meta[name="theme-color"]')) {
		meta.removeAttribute('media');
		meta.setAttribute('content', colour);
	}
}

function stored(): string | null {
	try {
		return localStorage.getItem(STORAGE_KEY);
	} catch {
		return null;
	}
}

export function initAppearance() {
	if (typeof window === 'undefined' || appearance.ready) return;
	Object.assign(appearance, parseAppearance(stored()));
	media = window.matchMedia('(prefers-color-scheme: dark)');
	media.addEventListener('change', () => {
		if (appearance.theme === 'auto') apply();
	});
	appearance.ready = true;
	apply();
}

export function setAppearance(change: Partial<Appearance>) {
	Object.assign(appearance, change);
	try {
		localStorage.setItem(STORAGE_KEY, JSON.stringify(current()));
	} catch {
		/* private browsing: the choice lasts for this page only */
	}
	apply();
}

export function resetAppearance() {
	setAppearance({ ...DEFAULTS });
	try {
		localStorage.removeItem(STORAGE_KEY);
	} catch {
		/* nothing stored */
	}
}
