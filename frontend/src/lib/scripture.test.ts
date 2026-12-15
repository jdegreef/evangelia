import { describe, expect, it } from 'vitest';
import { formatRef, owbUrl } from './scripture';

describe('formatRef', () => {
	it('names the book in the reader’s language', () => {
		expect(formatRef('JHN.3.16-18', 'en')).toBe('John 3:16–18');
		expect(formatRef('JHN.3.16', 'es')).toBe('Juan 3:16');
		expect(formatRef('1CO.15', 'en')).toBe('1 Corinthians 15');
	});
	it('leaves an unknown shape as written', () => {
		expect(formatRef('nonsense', 'en')).toBe('nonsense');
	});
});

describe('owbUrl', () => {
	it('builds a chapter or verse link in the reader’s language', () => {
		expect(owbUrl('JHN.3.16-18', 'en', 'https://owb.test')).toBe('https://owb.test/read/JHN/3/#v16');
		expect(owbUrl('1CO.15', 'es', 'https://owb.test')).toBe('https://owb.test/es/read/1CO/15/');
	});
});
