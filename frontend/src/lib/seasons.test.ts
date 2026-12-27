import { existsSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { locales } from './paraglide/runtime';
import { SEASON_LINKS, WRITTEN_IN, easter, seasonOn, seasonPages } from './seasons';

const day = (s: string) => new Date(s + 'T12:00:00');

describe('the Christian year', () => {
	it('finds Easter', () => {
		expect(new Date(easter(2026)).toISOString().slice(0, 10)).toBe('2026-04-05');
		expect(new Date(easter(2027)).toISOString().slice(0, 10)).toBe('2027-03-28');
		expect(new Date(easter(2024)).toISOString().slice(0, 10)).toBe('2024-03-31');
	});
	it('names the seasons', () => {
		expect(seasonOn(day('2027-02-10'))).toBe('lent'); // Ash Wednesday 2027
		expect(seasonOn(day('2027-02-09'))).toBeNull();
		expect(seasonOn(day('2027-03-21'))).toBe('holy_week'); // Palm Sunday
		expect(seasonOn(day('2027-03-28'))).toBe('easter');
		expect(seasonOn(day('2027-04-04'))).toBe('easter');
		expect(seasonOn(day('2027-04-05'))).toBeNull();
		expect(seasonOn(day('2027-05-16'))).toBe('pentecost');
		expect(seasonOn(day('2026-11-29'))).toBe('advent'); // first Sunday of Advent 2026
		expect(seasonOn(day('2026-11-28'))).toBeNull();
		expect(seasonOn(day('2026-12-25'))).toBe('christmas');
		expect(seasonOn(day('2027-01-06'))).toBe('christmas');
		expect(seasonOn(day('2027-01-07'))).toBeNull();
		expect(seasonOn(day('2027-07-01'))).toBeNull();
	});
	it('points to the Easter invitation guide from early March 2027', () => {
		expect(seasonOn(day('2027-03-01'))).toBe('lent');
		expect(SEASON_LINKS.lent.pages).toContain('/guides/easter-invitation/');
		expect(SEASON_LINKS.holy_week.pages).toContain('/guides/easter-invitation/');
	});
	it('knows every language each season article is written in', () => {
		for (const [path, written] of Object.entries(WRITTEN_IN)) {
			const slug = path.split('/')[2];
			const found = locales.filter((l) =>
				existsSync(new URL(`../../../backend/content/seed/articles/${l}/${slug}.md`, import.meta.url))
			);
			expect([...written].sort(), path).toEqual([...found].sort());
		}
	});
	it('links an article only in the languages it is written in', () => {
		expect(seasonPages('easter', 'es')).toContain('/articles/what-is-easter/');
		expect(seasonPages('easter', 'fr')).not.toContain('/articles/what-is-easter/');
		expect(seasonPages('easter', 'fr')).toContain('/evidence/');
	});
});
