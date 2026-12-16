import { describe, expect, it } from 'vitest';
import { nestHeadings, renderMarkdown, sectionsOf } from './markdown';

const localize = (href: string) => `/es${href}`;

describe('renderMarkdown', () => {
	it('links Scripture to Open Word Bible', () => {
		const html = renderMarkdown('See [John 3:16](owb:JHN.3.16).', 'en', localize);
		expect(html).toContain('href="https://openwordbible.org/jhn/3/#v16"');
	});
	it('gives site links the reader’s language', () => {
		const html = renderMarkdown('[Evil](/questions/problem-of-evil/)', 'es', localize);
		expect(html).toContain('href="/es/questions/problem-of-evil/"');
	});
	it('leaves outside links alone', () => {
		expect(renderMarkdown('[x](https://example.org/)', 'en', localize)).toContain('href="https://example.org/"');
	});
});

describe('nestHeadings and sectionsOf', () => {
	it('moves headings down a level and anchors them', () => {
		const html = nestHeadings(renderMarkdown('## Freedom\n\nText\n\n## A world *out* of joint\n\n### Detail', 'en', localize));
		expect(html).toContain('<h3 id="freedom">Freedom</h3>');
		expect(html).toContain('<h3 id="a-world-out-of-joint">A world <em>out</em> of joint</h3>');
		expect(html).toContain('<h4 id="detail">Detail</h4>');
		expect(sectionsOf(html)).toEqual([
			{ id: 'freedom', title: 'Freedom' },
			{ id: 'a-world-out-of-joint', title: 'A world out of joint' }
		]);
	});
	it('keeps anchors unique and handles accents', () => {
		const html = nestHeadings('<h2>Razón</h2><h2>Razón</h2>');
		expect(sectionsOf(html).map((s) => s.id)).toEqual(['razon', 'razon-2']);
	});
	it('finds no sections in text without headings', () => {
		expect(sectionsOf(nestHeadings('<p>Plain</p>'))).toEqual([]);
	});
});
