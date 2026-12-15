import { describe, expect, it } from 'vitest';
import { countWords, readingMinutes } from './reading';

describe('countWords', () => {
	it('counts words, not markup or link targets', () => {
		expect(countWords('## A title\n\nOne [two](https://example.com/three-four) *three*.')).toBe(5);
	});
	it('counts Spanish words with accents', () => {
		expect(countWords('¿Existió Jesús realmente?')).toBe(3);
	});
});

describe('readingMinutes', () => {
	it('is at least one minute', () => {
		expect(readingMinutes('')).toBe(1);
	});
	it('rounds at about 220 words a minute, over every body given', () => {
		const words = Array(330).fill('word').join(' ');
		expect(readingMinutes(words, words)).toBe(3);
	});
});
