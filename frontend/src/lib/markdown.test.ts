import { describe, expect, it } from 'vitest';
import { renderMarkdown } from './markdown';

const localize = (href: string) => `/es${href}`;

describe('renderMarkdown', () => {
	it('links Scripture to Open Word Bible', () => {
		const html = renderMarkdown('See [John 3:16](owb:JHN.3.16).', 'en', localize);
		expect(html).toContain('href="https://openwordbible.org/read/JHN/3/#v16"');
	});
	it('gives site links the reader’s language', () => {
		const html = renderMarkdown('[Evil](/questions/problem-of-evil/)', 'es', localize);
		expect(html).toContain('href="/es/questions/problem-of-evil/"');
	});
	it('leaves outside links alone', () => {
		expect(renderMarkdown('[x](https://example.org/)', 'en', localize)).toContain('href="https://example.org/"');
	});
});
