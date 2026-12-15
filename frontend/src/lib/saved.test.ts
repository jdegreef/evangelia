import { describe, expect, it } from 'vitest';
import { parseSaved, sectionOf } from './saved.svelte';

describe('saved pages', () => {
	it('keeps only well-formed site paths', () => {
		const raw = JSON.stringify([
			{ path: '/questions/a/', title: 'A' },
			{ path: '//evil.test/', title: 'B' },
			{ path: 'https://evil.test/', title: 'C' },
			{ path: '/x/' },
			null
		]);
		expect(parseSaved(raw).map((i) => i.path)).toEqual(['/questions/a/']);
		expect(parseSaved('{')).toEqual([]);
		expect(parseSaved('{"a":1}')).toEqual([]);
		expect(parseSaved(null)).toEqual([]);
	});
	it('finds the section with or without a language', () => {
		expect(sectionOf('/es/testimonies/x/')).toBe('testimonies');
		expect(sectionOf('/questions/x/')).toBe('questions');
		expect(sectionOf('/')).toBe('');
	});
});
