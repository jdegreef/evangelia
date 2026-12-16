import { describe, expect, it } from 'vitest';
import { renderAnswer, sourceHref } from './ask';

const localize = (href: string) => `/es${href}`;

describe('renderAnswer', () => {
	it('turns numbered citations into superscript links in the reader’s language', () => {
		const html = renderAnswer('God gives freedom. [[1]](/questions/why-evil/)', 'es', localize);
		expect(html).toContain('<sup class="cite"><a href="/es/questions/why-evil/">1</a></sup>');
	});
	it('links Scripture to Open Word Bible', () => {
		const html = renderAnswer('See [John 3:16](owb:JHN.3.16). [[2]](owb:JHN.3.16)', 'en', localize);
		expect(html).toContain('href="https://openwordbible.org/jhn/3/#v16">John 3:16</a>');
		expect(html).toContain('<sup class="cite"><a href="https://openwordbible.org/jhn/3/#v16">2</a></sup>');
	});
	it('never makes a bare web address a link', () => {
		expect(renderAnswer('Go to https://example.org now', 'en', localize)).not.toContain('<a');
	});
	it('keeps escaped HTML as text', () => {
		expect(renderAnswer('&lt;script&gt;', 'en', localize)).not.toContain('<script>');
	});
});

describe('sourceHref', () => {
	it('sends a passage to Open Word Bible and a page to the site', () => {
		expect(
			sourceHref(
				{
					n: 1,
					kind: 'scripture',
					title: 'ROM.8.28',
					path: 'owb:ROM.8.28',
					ref: 'ROM.8.28'
				},
				'en',
				localize
			)
		).toBe('https://openwordbible.org/rom/8/#v28');
		expect(sourceHref({ n: 1, kind: 'questions', title: 'x', path: '/questions/x/' }, 'es', localize)).toBe('/es/questions/x/');
	});
});
