import { describe, expect, it } from 'vitest';
import { linkTerms, MAX_LINKS } from './glossaryLinks';

const terms = [
	{ slug: 'atonement', title: 'Atonement' },
	{ slug: 'holy-spirit', title: 'Holy Spirit' },
	{ slug: 'spirit', title: 'Spirit' },
	{ slug: 'grace', title: 'grace' }
];
const href = (slug: string) => `/glossary/#${slug}`;

describe('linkTerms', () => {
	it('links the first use of each term, keeping its case', () => {
		expect(linkTerms('The atonement is grace. Atonement again.', terms, href)).toBe(
			'The [atonement](/glossary/#atonement) is [grace](/glossary/#grace). Atonement again.'
		);
	});

	it('prefers the longer term and matches whole words only', () => {
		expect(linkTerms('The Holy Spirit, gracefully.', terms, href)).toBe('The [Holy Spirit](/glossary/#holy-spirit), gracefully.');
	});

	it('leaves headings, quotations, code and existing links alone', () => {
		const md = '## Grace\n> grace in Scripture\n`grace`\n[grace](/x/) and then grace';
		expect(linkTerms(md, terms, href)).toBe('## Grace\n> grace in Scripture\n`grace`\n[grace](/x/) and then [grace](/glossary/#grace)');
	});

	it('shares what is linked across parts of a page, up to a limit', () => {
		const seen = new Set<string>();
		linkTerms('grace', terms, href, seen);
		expect(linkTerms('grace', terms, href, seen)).toBe('grace');
		const many = Array.from({ length: MAX_LINKS + 2 }, (_, i) => ({ slug: `t${i}`, title: `term${i}` }));
		const out = linkTerms(many.map((t) => t.title).join(' '), many, href);
		expect(out.match(/\]\(/g)).toHaveLength(MAX_LINKS);
	});

	it('matches inside words in scripts without spaces', () => {
		expect(linkTerms('这是恩典的意思', [{ slug: 'grace', title: '恩典' }], href)).toBe('这是[恩典](/glossary/#grace)的意思');
	});
});
