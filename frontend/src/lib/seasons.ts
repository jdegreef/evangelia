/**
 * The Christian year on the home page, as Ochorus greets its holy days
 * (ochorus/frontend/src/lib/holyDays.ts): in Advent and at Christmas, in Lent,
 * Holy Week and Eastertide, and at Pentecost, a short band says what the
 * season is about and points to the pages that answer its questions (the
 * resurrection at Easter, the Incarnation at Christmas). Western dates.
 * Worked out in the browser, so a page built once still changes on the day.
 */

export type Season = 'advent' | 'christmas' | 'lent' | 'holy_week' | 'easter' | 'pentecost';

export interface SeasonLink {
	href: string;
	/** A Question's slug (its title comes from the API) or a message key. */
	question?: string;
}

/** Pages each season points to: Questions by slug, plus site pages. */
export const SEASON_LINKS: Record<Season, { questions: string[]; pages: string[] }> = {
	advent: { questions: ['did-jesus-exist', 'did-jesus-claim-to-be-god'], pages: ['/share/the-big-story/'] },
	christmas: { questions: ['did-jesus-exist', 'trinity'], pages: ['/articles/why-was-jesus-born/', '/share/the-big-story/'] },
	lent: {
		questions: ['why-did-jesus-die', 'good-enough'],
		pages: ['/plans/meet-jesus/', '/guides/easter-invitation/']
	},
	holy_week: { questions: ['why-did-jesus-die', 'did-jesus-rise'], pages: ['/articles/what-is-easter/', '/guides/easter-invitation/'] },
	easter: { questions: ['did-jesus-rise', 'miracles'], pages: ['/articles/what-is-easter/', '/evidence/', '/new/'] },
	pentecost: { questions: ['doubt'], pages: ['/share/', '/courses/sharing-your-faith/'] }
};

/** Season pages not yet written in every language, and where they exist. */
export const WRITTEN_IN: Record<string, string[]> = {
	'/articles/why-was-jesus-born/': ['en', 'es', 'pt', 'hi', 'zh'],
	'/articles/what-is-easter/': ['en', 'es', 'pt', 'hi', 'zh']
};

/** The season's pages that exist in a language, so no link leads nowhere. */
export function seasonPages(season: Season, locale: string): string[] {
	return SEASON_LINKS[season].pages.filter((p) => WRITTEN_IN[p]?.includes(locale) ?? true);
}

const DAY = 86_400_000;
const utc = (y: number, m: number, d: number) => Date.UTC(y, m - 1, d);

/** Western Easter Sunday (Anonymous Gregorian algorithm), as a UTC day. */
export function easter(year: number): number {
	const a = year % 19;
	const b = Math.floor(year / 100);
	const c = year % 100;
	const d = Math.floor(b / 4);
	const e = b % 4;
	const f = Math.floor((b + 8) / 25);
	const g = Math.floor((b - f + 1) / 3);
	const h = (19 * a + b - d - g + 15) % 30;
	const i = Math.floor(c / 4);
	const k = c % 4;
	const l = (32 + 2 * e + 2 * i - h - k) % 7;
	const m = Math.floor((a + 11 * h + 22 * l) / 451);
	const month = Math.floor((h + l - 7 * m + 114) / 31);
	const day = ((h + l - 7 * m + 114) % 31) + 1;
	return utc(year, month, day);
}

/** The season on a calendar day, or null in Ordinary Time. */
export function seasonOn(date: Date): Season | null {
	const y = date.getFullYear();
	const t = utc(y, date.getMonth() + 1, date.getDate());
	const e = easter(y);
	if (t >= e - 46 * DAY && t < e - 7 * DAY) return 'lent'; // Ash Wednesday to Palm Sunday
	if (t >= e - 7 * DAY && t < e) return 'holy_week';
	if (t >= e && t < e + 8 * DAY) return 'easter'; // Easter Sunday and its octave
	if (t >= e + 49 * DAY && t < e + 50 * DAY) return 'pentecost';
	const christmas = utc(y, 12, 25);
	// Advent starts on the fourth Sunday before Christmas.
	const weekday = new Date(christmas).getUTCDay();
	const advent = christmas - ((weekday === 0 ? 7 : weekday) + 21) * DAY;
	if (t >= advent && t < christmas) return 'advent';
	if (t >= christmas || t <= utc(y, 1, 6)) return 'christmas'; // to Epiphany
	return null;
}
