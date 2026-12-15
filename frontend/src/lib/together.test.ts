import { describe, expect, it } from 'vitest';
import { currentDay, parseTogether, togetherUrl } from './together';

describe('read together', () => {
	it('parses the link and refuses bad dates', () => {
		expect(parseTogether(new URLSearchParams('together=2027-01-04&pace=weekdays'))).toEqual({
			start: '2027-01-04',
			pace: 'weekdays'
		});
		expect(parseTogether(new URLSearchParams('together=2027-02-30'))).toBeNull();
		expect(parseTogether(new URLSearchParams('together=soon'))).toBeNull();
		expect(parseTogether(new URLSearchParams('together=2027-01-04&pace=x'), 'weekly')?.pace).toBe('weekly');
	});

	it('counts daily', () => {
		const t = { start: '2027-01-04', pace: 'daily' as const };
		expect(currentDay(t, '2027-01-03', 10)).toBe(0);
		expect(currentDay(t, '2027-01-04', 10)).toBe(1);
		expect(currentDay(t, '2027-01-06', 10)).toBe(3);
		expect(currentDay(t, '2027-02-01', 10)).toBe(11);
	});

	it('skips weekends on weekdays', () => {
		// 2027-01-04 is a Monday.
		const t = { start: '2027-01-04', pace: 'weekdays' as const };
		expect(currentDay(t, '2027-01-08', 10)).toBe(5);
		expect(currentDay(t, '2027-01-09', 10)).toBe(5);
		expect(currentDay(t, '2027-01-11', 10)).toBe(6);
		// Starting on a Saturday begins on Monday.
		const sat = { start: '2027-01-09', pace: 'weekdays' as const };
		expect(currentDay(sat, '2027-01-10', 10)).toBe(0);
		expect(currentDay(sat, '2027-01-11', 10)).toBe(1);
	});

	it('moves weekly', () => {
		const t = { start: '2027-01-04', pace: 'weekly' as const };
		expect(currentDay(t, '2027-01-10', 8)).toBe(1);
		expect(currentDay(t, '2027-01-11', 8)).toBe(2);
	});

	it('builds the link from the page address', () => {
		expect(togetherUrl('https://evangelia.life/es/plans/x/?a=1#d', { start: '2027-01-04', pace: 'daily' })).toBe(
			'https://evangelia.life/es/plans/x/?together=2027-01-04&pace=daily'
		);
	});
});
