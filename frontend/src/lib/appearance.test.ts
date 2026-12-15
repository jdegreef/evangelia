import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import {
	attributes,
	CHROME,
	chromeColour,
	DEFAULTS,
	FIXED_CHROME,
	FONTS,
	isDefault,
	LEADINGS,
	MOTIONS,
	PALETTES,
	parseAppearance,
	resolveTheme,
	SIZES,
	stepSize,
	STORAGE_KEY,
	THEMES,
	type Appearance
} from './appearance';

const html = readFileSync(new URL('../app.html', import.meta.url), 'utf8');
// Comments out, so a rule's declarations split cleanly.
const css = readFileSync(new URL('../app.css', import.meta.url), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');

describe('parseAppearance', () => {
	it('gives the defaults for nothing or nonsense', () => {
		expect(parseAppearance(null)).toEqual(DEFAULTS);
		expect(parseAppearance('not json')).toEqual(DEFAULTS);
		expect(parseAppearance('[1,2]')).toEqual(DEFAULTS);
		expect(parseAppearance('{"theme":"purple","size":7}')).toEqual(DEFAULTS);
	});
	it('keeps known values', () => {
		const a = { theme: 'night', palette: 'dawn', font: 'readable', size: 'xl', leading: 'roomy', motion: 'reduce' };
		expect(parseAppearance(JSON.stringify(a))).toEqual(a);
	});
});

describe('resolving and applying', () => {
	it('automatic follows the device', () => {
		expect(resolveTheme('auto', true)).toBe('dark');
		expect(resolveTheme('auto', false)).toBe('light');
		expect(resolveTheme('sepia', true)).toBe('sepia');
	});
	it('sets only data-theme for the defaults', () => {
		expect(attributes(DEFAULTS, false)).toEqual({
			'data-theme': 'light',
			'data-palette': null,
			'data-font': null,
			'data-size': null,
			'data-leading': null,
			'data-motion': null
		});
		expect(isDefault(DEFAULTS)).toBe(true);
	});
	it('colours the browser bar by palette, and by theme where the palette does not apply', () => {
		const a: Appearance = { ...DEFAULTS, palette: 'cathedral', theme: 'dark' };
		expect(chromeColour(a, false)).toBe(CHROME.cathedral.dark);
		expect(chromeColour({ ...a, theme: 'night' }, false)).toBe(FIXED_CHROME.night);
	});
	it('steps the text size within its ends', () => {
		expect(stepSize('m', 1)).toBe('l');
		expect(stepSize('s', -1)).toBe('s');
		expect(stepSize('xxl', 1)).toBe('xxl');
	});
});

/** Run app.html's boot script against stored choices and a device setting. */
function boot(stored: string | null, deviceDark: boolean) {
	const script = html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
	if (!script) throw new Error('no boot script in app.html');
	const attrs: Record<string, string> = {};
	const metas = [0, 1].map(() => {
		const m: Record<string, string | null> = { media: 'x', content: '' };
		return {
			m,
			removeAttribute: (n: string) => (m[n] = null),
			setAttribute: (n: string, v: string) => (m[n] = v)
		};
	});
	const env = {
		localStorage: { getItem: (k: string) => (k === STORAGE_KEY ? stored : null) },
		window: { matchMedia: () => ({ matches: deviceDark }) },
		document: {
			documentElement: { setAttribute: (n: string, v: string) => (attrs[n] = v) },
			querySelectorAll: () => metas
		}
	};
	new Function('localStorage', 'window', 'document', script)(env.localStorage, env.window, env.document);
	return { attrs, chrome: metas[0].m.media === null ? metas[0].m.content : null };
}

describe('the boot script in app.html', () => {
	const samples: Appearance[] = [DEFAULTS];
	for (const theme of THEMES) for (const palette of PALETTES) samples.push({ ...DEFAULTS, theme, palette });
	samples.push({ theme: 'sepia', palette: 'olive', font: FONTS[2], size: SIZES[4], leading: LEADINGS[0], motion: MOTIONS[1] });

	it('applies the same attributes and bar colour as $lib/appearance', () => {
		for (const a of samples) {
			for (const dark of [false, true]) {
				const { attrs, chrome } = boot(JSON.stringify(a), dark);
				const want = Object.fromEntries(Object.entries(attributes(a, dark)).filter(([, v]) => v !== null));
				expect(attrs, JSON.stringify(a)).toEqual(want);
				const scoped = a.theme === 'auto' && a.palette === 'oxblood';
				expect(chrome).toBe(scoped ? null : chromeColour(a, dark));
			}
		}
	});
	it('survives a broken stored value', () => {
		expect(boot('{oops', true).attrs).toEqual({});
		expect(boot(null, true).attrs).toEqual({ 'data-theme': 'dark' });
	});
});

/** The declarations of the first rule with exactly this selector. */
function rule(selector: string): Record<string, string> {
	const at = css.indexOf(`${selector} {`);
	if (at < 0) throw new Error(`no rule ${selector}`);
	const body = css.slice(css.indexOf('{', at) + 1, css.indexOf('}', at));
	return Object.fromEntries(
		body
			.split(';')
			.map((d) => d.trim())
			.filter(Boolean)
			.map((d) => [d.slice(0, d.indexOf(':')).trim(), d.slice(d.indexOf(':') + 1).trim()])
	);
}

describe('app.css', () => {
	it('keeps the chosen and the no-script dark grounds the same', () => {
		expect(rule(":root[data-theme='dark']")).toEqual(rule('\t:root:not([data-theme])'));
	});
	it("paints each palette's ground as the browser bar expects", () => {
		expect(rule(':root')['--bg']).toBe(CHROME.oxblood.light);
		expect(rule(":root[data-theme='dark']")['--bg']).toBe(CHROME.oxblood.dark);
		for (const p of PALETTES.filter((p) => p !== 'oxblood')) {
			expect(rule(`:root[data-theme='light'][data-palette='${p}']`)['--bg']).toBe(CHROME[p].light);
			expect(rule(`:root[data-theme='dark'][data-palette='${p}']`)['--bg']).toBe(CHROME[p].dark);
			expect(rule(`:root[data-theme='sepia'][data-palette='${p}']`)['--accent']).toBeTruthy();
		}
		for (const t of ['sepia', 'night', 'contrast'] as const) {
			expect(rule(`:root[data-theme='${t}']`)['--bg']).toBe(FIXED_CHROME[t]);
		}
	});
	it('defines the same colour tokens in every brightness mode', () => {
		const names = (r: Record<string, string>) => Object.keys(r).filter((k) => k.startsWith('--') && k !== '--accent-contrast');
		const dark = names(rule(":root[data-theme='dark']"));
		for (const t of ['night', 'contrast']) {
			expect(names(rule(`:root[data-theme='${t}']`)).sort()).toEqual(dark.sort());
		}
	});
});

/** WCAG contrast of two #rrggbb colours. */
function contrast(a: string, b: string): number {
	const lum = (hex: string) => {
		const [r, g, bl] = [1, 3, 5].map((i) => {
			const c = parseInt(hex.slice(i, i + 2), 16) / 255;
			return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
		});
		return 0.2126 * r + 0.7152 * g + 0.0722 * bl;
	};
	const [hi, lo] = [lum(a), lum(b)].sort((x, y) => y - x);
	return (hi + 0.05) / (lo + 0.05);
}

describe('contrast in every look', () => {
	const base = rule(':root');
	const dark = { ...base, ...rule(":root[data-theme='dark']") };
	const sepia = { ...base, ...rule(":root[data-theme='sepia']") };
	const looks: Record<string, Record<string, string>> = {
		light: base,
		dark,
		sepia,
		night: { ...base, ...rule(":root[data-theme='night']") },
		contrast: { ...base, ...rule(":root[data-theme='contrast']") }
	};
	for (const p of PALETTES.filter((p) => p !== 'oxblood')) {
		looks[`light ${p}`] = { ...base, ...rule(`:root[data-theme='light'][data-palette='${p}']`) };
		looks[`dark ${p}`] = { ...dark, ...rule(`:root[data-theme='dark'][data-palette='${p}']`) };
		looks[`sepia ${p}`] = { ...sepia, ...rule(`:root[data-theme='sepia'][data-palette='${p}']`) };
	}
	const text: [string, string[]][] = [
		['--text', ['--bg', '--surface', '--surface-2']],
		['--muted', ['--bg', '--surface', '--surface-2']],
		['--accent', ['--bg', '--surface', '--surface-2', '--accent-soft']],
		['--gold', ['--bg', '--surface']],
		['--accent-contrast', ['--accent']]
	];
	for (const [name, t] of Object.entries(looks)) {
		it(`${name}: text 4.5:1, control edges 3:1`, () => {
			for (const [fg, grounds] of text) {
				for (const bg of grounds) expect(contrast(t[fg], t[bg]), `${fg} on ${bg}`).toBeGreaterThanOrEqual(4.5);
			}
			for (const bg of ['--bg', '--surface']) {
				expect(contrast(t['--line-strong'], t[bg]), `--line-strong on ${bg}`).toBeGreaterThanOrEqual(3);
			}
		});
	}
});
