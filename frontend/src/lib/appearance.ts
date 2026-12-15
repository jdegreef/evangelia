/**
 * The reader's appearance choices, as the sister sites offer them: Open Word
 * Bible's brightness modes, text size, typeface and line spacing, and
 * Ochorus's colour palettes. Kept on this device (localStorage), never in an
 * account. Each choice is an attribute on <html> (data-theme, data-palette,
 * data-font, data-size, data-leading, data-motion) that app.css styles.
 *
 * The boot script in app.html applies the stored choices before first paint,
 * so a page never flashes the default look. It is a copy of `resolve` and
 * `attributes` below in plain script; appearance.test.ts checks the two agree.
 */

export const THEMES = ['auto', 'light', 'sepia', 'dark', 'night', 'contrast'] as const;
export const PALETTES = ['oxblood', 'cathedral', 'olive', 'hearth', 'dawn', 'monastery'] as const;
export const FONTS = ['book', 'modern', 'readable'] as const;
export const SIZES = ['s', 'm', 'l', 'xl', 'xxl'] as const;
export const LEADINGS = ['compact', 'normal', 'roomy'] as const;
export const MOTIONS = ['full', 'reduce'] as const;

export type Theme = (typeof THEMES)[number];
export type AppliedTheme = Exclude<Theme, 'auto'>;
export type Palette = (typeof PALETTES)[number];
export type Font = (typeof FONTS)[number];
export type Size = (typeof SIZES)[number];
export type Leading = (typeof LEADINGS)[number];
export type Motion = (typeof MOTIONS)[number];

export interface Appearance {
	theme: Theme;
	palette: Palette;
	font: Font;
	size: Size;
	leading: Leading;
	motion: Motion;
}

export const DEFAULTS: Appearance = {
	theme: 'auto',
	palette: 'oxblood',
	font: 'book',
	size: 'm',
	leading: 'normal',
	motion: 'full'
};

/** The localStorage key; the boot script in app.html reads the same one. */
export const STORAGE_KEY = 'evangelia.appearance';

/** Text size as a percentage of the browser's own, for the stepper's label. */
export const SIZE_PERCENT: Record<Size, number> = { s: 90, m: 100, l: 112, xl: 125, xxl: 140 };

/**
 * The browser's own colour (address bar, phone status bar) for each applied
 * theme and palette; each equals that look's --bg in app.css. Sepia, night
 * and high contrast keep their own ground under every palette.
 */
export const CHROME: Record<Palette, { light: string; dark: string }> = {
	oxblood: { light: '#faf6ef', dark: '#16130f' },
	cathedral: { light: '#f5f6f8', dark: '#10141c' },
	olive: { light: '#f6f5ee', dark: '#121510' },
	hearth: { light: '#fbf4ec', dark: '#1a120e' },
	dawn: { light: '#fbf6f6', dark: '#17121a' },
	monastery: { light: '#f6f6f4', dark: '#141414' }
};
export const FIXED_CHROME: Record<'sepia' | 'night' | 'contrast', string> = {
	sepia: '#f4ecd8',
	night: '#000000',
	contrast: '#ffffff'
};

const oneOf = <T extends string>(list: readonly T[], v: unknown, fallback: T): T =>
	typeof v === 'string' && (list as readonly string[]).includes(v) ? (v as T) : fallback;

/** Read stored choices, keeping only known values. */
export function parseAppearance(raw: string | null): Appearance {
	let data: Record<string, unknown> = {};
	try {
		const parsed = JSON.parse(raw ?? '{}');
		if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) data = parsed;
	} catch {
		/* a broken value is the same as none */
	}
	return {
		theme: oneOf(THEMES, data.theme, DEFAULTS.theme),
		palette: oneOf(PALETTES, data.palette, DEFAULTS.palette),
		font: oneOf(FONTS, data.font, DEFAULTS.font),
		size: oneOf(SIZES, data.size, DEFAULTS.size),
		leading: oneOf(LEADINGS, data.leading, DEFAULTS.leading),
		motion: oneOf(MOTIONS, data.motion, DEFAULTS.motion)
	};
}

/** Automatic follows the device's light or dark setting. */
export function resolveTheme(theme: Theme, deviceDark: boolean): AppliedTheme {
	if (theme !== 'auto') return theme;
	return deviceDark ? 'dark' : 'light';
}

/** The attributes for <html>; a default value sets no attribute. */
export function attributes(a: Appearance, deviceDark: boolean): Record<string, string | null> {
	return {
		'data-theme': resolveTheme(a.theme, deviceDark),
		'data-palette': a.palette === DEFAULTS.palette ? null : a.palette,
		'data-font': a.font === DEFAULTS.font ? null : a.font,
		'data-size': a.size === DEFAULTS.size ? null : a.size,
		'data-leading': a.leading === DEFAULTS.leading ? null : a.leading,
		'data-motion': a.motion === DEFAULTS.motion ? null : a.motion
	};
}

/** The browser chrome colour for what is applied. */
export function chromeColour(a: Appearance, deviceDark: boolean): string {
	const applied = resolveTheme(a.theme, deviceDark);
	if (applied === 'light' || applied === 'dark') return CHROME[a.palette][applied];
	return FIXED_CHROME[applied];
}

/** One step up or down the size scale, stopping at its ends. */
export function stepSize(size: Size, by: 1 | -1): Size {
	const i = SIZES.indexOf(size) + by;
	return SIZES[Math.min(SIZES.length - 1, Math.max(0, i))];
}

export function isDefault(a: Appearance): boolean {
	return (Object.keys(DEFAULTS) as (keyof Appearance)[]).every((k) => a[k] === DEFAULTS[k]);
}
