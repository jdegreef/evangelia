import { describe, expect, it } from 'vitest';
import { pickOfWeek, snippet, weekNumber } from './embed';

describe('church widget', () => {
	it('changes on Mondays', () => {
		const sunday = new Date(2027, 0, 3);
		const monday = new Date(2027, 0, 4);
		const friday = new Date(2027, 0, 8);
		expect(weekNumber(monday)).toBe(weekNumber(sunday) + 1);
		expect(weekNumber(friday)).toBe(weekNumber(monday));
	});
	it('cycles through the list', () => {
		const list = ['a', 'b', 'c'];
		const picks = [0, 7, 14, 21].map((d) => pickOfWeek(list, new Date(2027, 0, 4 + d)));
		expect(new Set(picks.slice(0, 3)).size).toBe(3);
		expect(picks[3]).toBe(picks[0]);
		expect(pickOfWeek([], new Date())).toBeUndefined();
	});
	it('writes the snippet', () => {
		expect(snippet('https://evangelia.life', 'question', 'es')).toBe(
			'<script src="https://evangelia.life/embed.js" data-widget="question" data-lang="es" async></script>'
		);
	});
});
