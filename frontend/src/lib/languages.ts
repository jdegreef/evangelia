/** Each language the site speaks, by its own name (the language menu, llms.txt). */
export const LANGUAGE_NAMES: Record<string, string> = {
	en: 'English',
	es: 'Español',
	pt: 'Português',
	fr: 'Français',
	id: 'Bahasa Indonesia',
	sw: 'Kiswahili',
	hi: 'हिन्दी',
	zh: '简体中文',
	ar: 'العربية',
	fa: 'فارسی',
	tl: 'Tagalog',
	ko: '한국어',
	ru: 'Русский',
	ja: '日本語'
};

/** Languages written right to left: the page gets dir="rtl". */
export const RTL_LANGUAGES: ReadonlySet<string> = new Set(['ar', 'fa']);

/**
 * Where the language menu goes from a page (a de-localized path) that exists
 * only in `languages`: the page itself, or, in a language without it, its
 * section's index. Never the page's parent, which may be missing too (a
 * lesson's course is written in no language the lesson isn't).
 */
export function pathInLanguage(path: string, languages: readonly string[] | undefined, locale: string): string {
	if (!languages || languages.includes(locale)) return path;
	return path.replace(/^(\/[^/]+\/).*$/, '$1');
}

export function textDirection(locale: string): 'rtl' | 'ltr' {
	return RTL_LANGUAGES.has(locale) ? 'rtl' : 'ltr';
}
