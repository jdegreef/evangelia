import { m } from './paraglide/messages';
import type { Category, TestimonySummary, Verification } from './types';

export const CATEGORIES: [Category, () => string][] = [
	['conversion', m.testimony_category_conversion],
	['miracle', m.testimony_category_miracle],
	['prayer', m.testimony_category_prayer],
	['ministry', m.testimony_category_ministry],
	['deliverance', m.testimony_category_deliverance]
];

export const categoryLabel = (category: string) => CATEGORIES.find(([c]) => c === category)?.[1]() ?? category;

const BACKGROUNDS: Record<string, () => string> = {
	atheist: m.testimony_background_atheist,
	muslim: m.testimony_background_muslim,
	hindu: m.testimony_background_hindu,
	buddhist: m.testimony_background_buddhist,
	jewish: m.testimony_background_jewish,
	new_age: m.testimony_background_new_age,
	nominal: m.testimony_background_nominal,
	addiction: m.testimony_background_addiction,
	prison: m.testimony_background_prison,
	other_faith: m.testimony_background_other_faith
};

export const backgroundLabel = (background: string) => BACKGROUNDS[background]?.() ?? background;

const VERIFICATION: Record<Verification, () => string> = {
	self_reported: m.testimony_verification_self_reported,
	church: m.testimony_verification_church,
	documented: m.testimony_verification_documented,
	published: m.testimony_verification_published
};

export const verificationLabel = (v: Verification) => VERIFICATION[v]?.() ?? v;

/** "CR" as "Costa Rica" in the reader's language. */
export function countryName(code: string, locale: string): string {
	if (!code) return '';
	try {
		return new Intl.DisplayNames([locale], { type: 'region' }).of(code) ?? code;
	} catch {
		return code;
	}
}

export const decadeOf = (year: number | null) => (year ? Math.floor(year / 10) * 10 : null);

/** The "where and when" line: a protected identity shows the country only. */
export function whereWhen(t: TestimonySummary, locale: string): string {
	const country = countryName(t.country, locale);
	const place = t.protect_identity
		? country
		: [t.place, t.place.includes(country) ? '' : country].filter(Boolean).join(', ');
	return [t.person_name, place, t.year ?? ''].filter(Boolean).join(' · ');
}

export type Media = 'video' | 'audio' | 'written';

export interface Filters {
	background: string;
	country: string;
	decade: string;
	media: string;
}

export const NO_FILTERS: Filters = {
	background: '',
	country: '',
	decade: '',
	media: ''
};

export function applyFilters(list: TestimonySummary[], f: Filters): TestimonySummary[] {
	return list.filter(
		(t) =>
			(!f.background || t.background === f.background) &&
			(!f.country || t.country === f.country) &&
			(!f.decade || String(decadeOf(t.year)) === f.decade) &&
			(!f.media ||
				(f.media === 'video' && t.has_video) ||
				(f.media === 'audio' && t.has_audio) ||
				(f.media === 'written' && !t.has_video && !t.has_audio))
	);
}

/** The values present in a list, so a filter offers only choices that find something. */
export function filterOptions(list: TestimonySummary[]) {
	const uniq = <T>(xs: T[]) => [...new Set(xs)].filter((x) => x !== '' && x !== null) as NonNullable<T>[];
	return {
		backgrounds: uniq(list.map((t) => t.background)),
		countries: uniq(list.map((t) => t.country)),
		decades: uniq(list.map((t) => decadeOf(t.year))).sort((a, b) => b - a),
		media: (['video', 'audio', 'written'] as Media[]).filter((x) =>
			list.some((t) => (x === 'video' ? t.has_video : x === 'audio' ? t.has_audio : !t.has_video && !t.has_audio))
		)
	};
}

/** A privacy-friendly embed for YouTube and Vimeo links, or null to show a plain link. */
export function embedUrl(url: string): string | null {
	let u: URL;
	try {
		u = new URL(url);
	} catch {
		return null;
	}
	const host = u.hostname.replace(/^www\.|^m\./, '');
	let id: string | null = null;
	if (host === 'youtu.be') id = u.pathname.slice(1);
	else if (host === 'youtube.com')
		id = u.searchParams.get('v') ?? /^\/(?:embed|shorts)\/([\w-]+)/.exec(u.pathname)?.[1] ?? null;
	if (id && /^[\w-]{6,20}$/.test(id)) return `https://www.youtube-nocookie.com/embed/${id}`;
	const vimeo = host === 'vimeo.com' && /^\/(\d+)/.exec(u.pathname)?.[1];
	if (vimeo) return `https://player.vimeo.com/video/${vimeo}?dnt=1`;
	return null;
}

/** Share links for the apps these stories spread through. */
export function shareLinks(url: string, text: string) {
	const u = encodeURIComponent(url);
	const t = encodeURIComponent(text);
	return [
		['WhatsApp', `https://wa.me/?text=${encodeURIComponent(`${text} ${url}`)}`],
		['Facebook', `https://www.facebook.com/sharer/sharer.php?u=${u}`],
		['X', `https://x.com/intent/post?url=${u}&text=${t}`],
		['Telegram', `https://t.me/share/url?url=${u}&text=${t}`],
		['Email', `mailto:?subject=${t}&body=${u}`]
	] as const;
}
