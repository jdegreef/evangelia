import { describe, expect, it } from 'vitest';
import { pathInLanguage } from './languages';

describe('the language menu', () => {
	const lesson = '/courses/who-is-jesus/did-he-exist/';
	it('stays on a page the language has', () => {
		expect(pathInLanguage(lesson, ['en', 'es'], 'es')).toBe(lesson);
		expect(pathInLanguage('/about/', undefined, 'fr')).toBe('/about/');
	});
	it("goes to the section's index when the page is not in the language", () => {
		expect(pathInLanguage(lesson, ['en', 'es'], 'fr')).toBe('/courses/');
		expect(pathInLanguage('/courses/who-is-jesus/guide/', ['en'], 'fr')).toBe('/courses/');
		expect(pathInLanguage('/articles/christmas/', ['en'], 'fr')).toBe('/articles/');
	});
});
