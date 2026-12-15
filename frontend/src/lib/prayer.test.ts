import { describe, expect, it } from 'vitest';
import { parsePrayer, reminderIcs } from './prayer.svelte';

describe('prayer list', () => {
	it('keeps well-formed names only', () => {
		const raw = JSON.stringify([{ id: 'a', name: 'Ana', note: 'Work' }, { id: 'b', name: ' ' }, { name: 'x' }, 3]);
		const list = parsePrayer(raw);
		expect(list.map((p) => p.name)).toEqual(['Ana']);
		expect(list[0].answered).toBeNull();
		expect(parsePrayer('nope')).toEqual([]);
	});

	it('writes a repeating calendar event', () => {
		const text = reminderIcs({
			title: 'Pray for Ana, Luis',
			description: 'Ask God; then listen.\nhttps://evangelia.life/prayer/',
			url: 'https://evangelia.life/prayer/',
			start: '2027-01-04',
			time: '07:30',
			rhythm: 'weekly',
			uid: 'abc',
			stamp: new Date('2027-01-01T10:00:00.000Z')
		});
		expect(text).toContain('DTSTART:20270104T073000\r\n');
		expect(text).toContain('RRULE:FREQ=WEEKLY\r\n');
		expect(text).toContain('SUMMARY:Pray for Ana\\, Luis\r\n');
		expect(text).toContain('DESCRIPTION:Ask God\; then listen.\\nhttps://evangelia.life/prayer/');
		expect(text).toContain('DTSTAMP:20270101T100000Z');
		expect(text.split('\r\n').every((l) => new TextEncoder().encode(l).length <= 75)).toBe(true);
		expect(text.endsWith('END:VCALENDAR\r\n')).toBe(true);
	});
});
