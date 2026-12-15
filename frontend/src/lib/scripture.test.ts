import { describe, expect, it } from 'vitest';
import { formatRef, owbUrl, refFromOwbUrl } from './scripture';

describe('formatRef', () => {
	it('names the book in the reader’s language', () => {
		expect(formatRef('JHN.3.16-18', 'en')).toBe('John 3:16–18');
		expect(formatRef('JHN.3.16', 'es')).toBe('Juan 3:16');
		expect(formatRef('JHN.3.16', 'pt')).toBe('João 3:16');
		expect(formatRef('1CO.15', 'en')).toBe('1 Corinthians 15');
	});
	it('leaves an unknown shape as written', () => {
		expect(formatRef('nonsense', 'en')).toBe('nonsense');
	});
});

describe('owbUrl', () => {
	it('builds a chapter or verse link in the reader’s language', () => {
		expect(owbUrl('JHN.3.16-18', 'en', 'https://owb.test')).toBe('https://owb.test/jhn/3/#v16');
		expect(owbUrl('1CO.15', 'es', 'https://owb.test')).toBe('https://owb.test/es/1co/15/');
	});
});

describe('refFromOwbUrl', () => {
	it('reads the verse back from owbUrl', () => {
		for (const [ref, locale] of [
			['JHN.3.16', 'en'],
			['1CO.15.3', 'es'],
			['ROM.10.9', 'pt']
		]) {
			expect(refFromOwbUrl(owbUrl(ref, locale, 'https://owb.test'), 'https://owb.test')).toBe(ref);
		}
		expect(refFromOwbUrl(owbUrl('JHN.3.16-18', 'en', 'https://owb.test'), 'https://owb.test')).toBe('JHN.3.16');
	});
	it('ignores chapters and other sites', () => {
		expect(refFromOwbUrl('https://owb.test/jhn/3/', 'https://owb.test')).toBeNull();
		expect(refFromOwbUrl('https://evil.test/jhn/3/#v16', 'https://owb.test')).toBeNull();
	});
});
