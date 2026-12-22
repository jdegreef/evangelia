import { describe, expect, it } from 'vitest';
import {
	alternates,
	breadcrumbLd,
	courseLd,
	definedTermSetLd,
	faqLd,
	graphLd,
	isIndexed,
	itemListLd,
	jsonLdTag,
	localePath,
	metaDescription,
	organizationLd,
	plainText,
	sitemapXml
} from './seo';

const SITE = 'https://evangelia.life';

describe('localePath', () => {
	it('leaves English unprefixed and prefixes other languages', () => {
		expect(localePath('/stories/', 'en')).toBe('/stories/');
		expect(localePath('/stories/', 'es')).toBe('/es/stories/');
	});
});

describe('alternates', () => {
	it('lists each language and an English x-default', () => {
		expect(alternates(SITE, '/articles/x/', ['en', 'es'])).toEqual([
			{ hreflang: 'en', href: 'https://evangelia.life/articles/x/' },
			{ hreflang: 'es', href: 'https://evangelia.life/es/articles/x/' },
			{ hreflang: 'x-default', href: 'https://evangelia.life/articles/x/' }
		]);
	});

	it('defaults to the only language when there is no English', () => {
		expect(alternates(SITE, '/stories/y/', ['es']).at(-1)).toEqual({
			hreflang: 'x-default',
			href: 'https://evangelia.life/es/stories/y/'
		});
	});
});

describe('sitemapXml', () => {
	it('writes one url per language with its translations', () => {
		const xml = sitemapXml(SITE, [{ path: '/articles/x/', languages: { en: '2026-12-01', es: null } }]);
		expect(xml.match(/<url>/g)).toHaveLength(2);
		expect(xml).toContain('<loc>https://evangelia.life/es/articles/x/</loc>');
		expect(xml).toContain('<lastmod>2026-12-01</lastmod>');
		expect(xml).toContain('hreflang="x-default"');
	});

	it('escapes XML', () => {
		expect(sitemapXml(SITE, [{ path: '/a&b/', languages: { en: null } }])).toContain('/a&amp;b/');
	});
});

describe('jsonLdTag', () => {
	it('cannot close its script tag early', () => {
		expect(jsonLdTag({ x: '</script><b>' })).not.toContain('</script><b>');
	});
});

describe('faqLd', () => {
	it('describes a question and its answer as plain text', () => {
		const ld = faqLd('Did Jesus rise?', plainText('**Yes.** See [Acts 2:32](owb:ACT.2.32).'), 'en');
		expect(ld.mainEntity[0].acceptedAnswer.text).toBe('Yes. See Acts 2:32.');
	});
});

describe('structured data', () => {
	it('builds breadcrumbs from Home in the page language', () => {
		const ld = breadcrumbLd('https://x.org', 'es', 'Inicio', [{ name: 'Preguntas', path: '/questions/' }]);
		expect(ld.itemListElement.map((i) => [i.position, i.name, i.item])).toEqual([
			[1, 'Inicio', 'https://x.org/es/'],
			[2, 'Preguntas', 'https://x.org/es/questions/']
		]);
	});

	it('describes a course as free and online, with its lessons', () => {
		const ld = courseLd({
			siteUrl: 'https://x.org',
			url: 'https://x.org/courses/a/',
			title: 'A',
			summary: '',
			language: 'en',
			minutes: 42.4,
			lessons: [{ title: 'One', summary: 'First' }]
		});
		expect(ld.isAccessibleForFree).toBe(true);
		expect(ld.description).toBe('A');
		expect(ld.hasCourseInstance.courseWorkload).toBe('PT42M');
		expect(ld.syllabusSections).toEqual([{ '@type': 'Syllabus', name: 'One', description: 'First' }]);
	});

	it('anchors glossary terms on the page', () => {
		const ld = definedTermSetLd('https://x.org/glossary/', 'Glossary', [{ term: 'Grace', definition: 'Gift', id: 'grace' }]);
		expect(ld.hasDefinedTerm[0].url).toBe('https://x.org/glossary/#grace');
	});

	it('merges several objects into one graph without their contexts', () => {
		const ld = graphLd(itemListLd('https://x.org', 'en', 'Q', [{ name: 'a', path: '/a/' }]), organizationLd('https://x.org'));
		expect(ld['@context']).toBe('https://schema.org');
		expect(ld['@graph'].map((g) => (g as { '@type': string })['@type'])).toEqual(['ItemList', 'Organization']);
		expect(ld['@graph'][0]).not.toHaveProperty('@context');
	});
});

describe('metaDescription', () => {
	it('keeps a short summary as it is', () => {
		expect(metaDescription('  One line.  ')).toBe('One line.');
	});
	it('keeps whole sentences that fit', () => {
		const text = `${'A'.repeat(100)}. ${'B'.repeat(80)}.`;
		expect(metaDescription(text)).toBe(`${'A'.repeat(100)}.`);
	});
	it('cuts at a word with an ellipsis when no sentence fits', () => {
		const out = metaDescription(`${'word '.repeat(60)}end.`);
		expect(out.length).toBeLessThanOrEqual(155);
		expect(out.endsWith('word…')).toBe(true);
	});
});

describe('isIndexed', () => {
	it('opens only the checked languages to search engines', () => {
		expect(isIndexed('en')).toBe(true);
		expect(isIndexed('pt')).toBe(true);
		expect(isIndexed('fr')).toBe(false);
	});
});
