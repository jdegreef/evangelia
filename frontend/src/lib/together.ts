/**
 * "Read together": a group follows one reading plan or course on the same
 * dates, carried entirely by a link, as Ochorus's planTogether
 * (ochorus/frontend/src/lib/planTogether.ts):
 *
 *   /plans/first-steps/?together=2027-01-04&pace=weekdays
 *
 * Nothing about the group is stored anywhere: no accounts, no member list,
 * no progress shared. Everyone who opens the link works out the same "today
 * is day 3" from the start date and the pace.
 */

export type Pace = 'daily' | 'weekdays' | 'weekly';
export const PACES: Pace[] = ['daily', 'weekdays', 'weekly'];

export interface Together {
	start: string;
	pace: Pace;
}

const ISO = /^(\d{4})-(\d{2})-(\d{2})$/;

/** A calendar date (YYYY-MM-DD) as a UTC day number, or null when not a real date. */
function dayNumber(iso: string): number | null {
	const m = ISO.exec(iso);
	if (!m) return null;
	const t = Date.UTC(+m[1], +m[2] - 1, +m[3]);
	const d = new Date(t);
	if (d.getUTCFullYear() !== +m[1] || d.getUTCMonth() !== +m[2] - 1 || d.getUTCDate() !== +m[3]) return null;
	return t / 86_400_000;
}

/** The local date as YYYY-MM-DD. */
export function localIso(date: Date): string {
	const p = (n: number) => String(n).padStart(2, '0');
	return `${date.getFullYear()}-${p(date.getMonth() + 1)}-${p(date.getDate())}`;
}

/** The group from a page's query string, or null. */
export function parseTogether(search: URLSearchParams, fallback: Pace = 'daily'): Together | null {
	const start = search.get('together') ?? '';
	if (dayNumber(start) === null) return null;
	const pace = search.get('pace') as Pace;
	return { start, pace: PACES.includes(pace) ? pace : fallback };
}

/**
 * Which day (or lesson) of `total` the group is on `today`: 0 before the
 * start, total + 1 once finished. Weekdays skip Saturday and Sunday (a start
 * on a weekend begins the next Monday); weekly moves on every seven days.
 */
export function currentDay(together: Together, today: string, total: number): number {
	const start = dayNumber(together.start);
	const now = dayNumber(today);
	if (start === null || now === null) return 0;
	if (now < start) return 0;
	let n: number;
	if (together.pace === 'weekly') n = Math.floor((now - start) / 7) + 1;
	else if (together.pace === 'daily') n = now - start + 1;
	else {
		// Count Mondays to Fridays from start to today, inclusive (1970-01-01 was a Thursday).
		n = 0;
		for (let d = start; d <= now; d++) {
			const weekday = (d + 4) % 7; // 0 Sunday … 6 Saturday
			if (weekday !== 0 && weekday !== 6) n++;
		}
		if (n === 0) return 0;
	}
	return Math.min(n, total + 1);
}

/** The link to send the group: the page's own address with the start and pace. */
export function togetherUrl(pageUrl: string, together: Together): string {
	const url = new URL(pageUrl);
	url.search = '';
	url.hash = '';
	url.searchParams.set('together', together.start);
	url.searchParams.set('pace', together.pace);
	return url.toString();
}
