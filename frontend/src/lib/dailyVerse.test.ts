import { describe, expect, it } from 'vitest';
import { DAILY_VERSES, verseFor } from './dailyVerse';

describe('verseFor', () => {
	it('gives every reader the same verse on a date, and the next one the next day', () => {
		const a = verseFor('2027-01-01');
		expect(verseFor('2027-01-01')).toBe(a);
		const i = DAILY_VERSES.indexOf(a as (typeof DAILY_VERSES)[number]);
		expect(verseFor('2027-01-02')).toBe(DAILY_VERSES[(i + 1) % DAILY_VERSES.length]);
	});

	it('lists each verse once, as a reference', () => {
		expect(new Set(DAILY_VERSES).size).toBe(DAILY_VERSES.length);
		for (const ref of DAILY_VERSES) expect(ref).toMatch(/^[1-3]?[A-Z]{2,3}\.\d+\.\d+(-\d+)?$/);
	});
});
