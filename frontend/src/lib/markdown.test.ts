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
	it('writes out and links a bare reference', () => {
		expect(renderMarkdown('He sends us (MAT.28.18-20, PSA.91).', 'es', localize)).toBe(
			'<p>He sends us (<a href="https://openwordbible.org/es/mat/28/#v18">Mateo 28:18–20</a>, <a href="https://openwordbible.org/es/psa/91/">Salmo 91</a>).</p>\n'
		);
	});
	it('leaves other codes and written links alone', () => {
		const html = renderMarkdown('ABC.12 and [John 3:16](owb:JHN.3.16)', 'en', localize);
		expect(html).toBe('<p>ABC.12 and <a href="https://openwordbible.org/jhn/3/#v16">John 3:16</a></p>\n');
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
