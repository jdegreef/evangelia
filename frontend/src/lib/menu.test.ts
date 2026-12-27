import { describe, expect, it } from 'vitest';
import { emptyFrom, groupSections, menuSections, SECTIONS, visibleSections } from './menu';

describe('menu sections', () => {
	it('hides a content section only when it is empty', () => {
		const shown = visibleSections(['testimonies', 'articles']).map((s) => s.href);
		expect(shown).not.toContain('/testimonies/');
		expect(shown).not.toContain('/articles/');
		expect(shown).toContain('/guides/');
		expect(shown).toContain('/questions/');
	});

	it('keeps every section when nothing is empty', () => {
		expect(visibleSections([])).toHaveLength(SECTIONS.length);
	});

	it('keeps the menus shorter than the footer, with no group lost', () => {
		const menu = groupSections([], menuSections());
		expect(menu.map((g) => g.group)).toEqual(['learn', 'share', 'yours', 'about']);
		const hrefs = menu.flatMap((g) => g.sections.map((s) => s.href));
		expect(hrefs).not.toContain('/library/');
		expect(hrefs).not.toContain('/presentations/');
		expect(groupSections([]).flatMap((g) => g.sections)).toHaveLength(SECTIONS.length);
	});

	it('groups the sections in order and drops empty groups', () => {
		const groups = groupSections([]);
		expect(groups.map((g) => g.group)).toEqual(['learn', 'share', 'yours', 'about']);
		const onlyLearn = groupSections([], SECTIONS.filter((s) => s.group === 'learn'));
		expect(onlyLearn.map((g) => g.group)).toEqual(['learn']);
	});
});

describe('emptyFrom', () => {
	it('counts an empty list as empty', () => {
		expect(emptyFrom({ articles: { results: [] }, guides: { results: [1] }, testimonies: [] })).toEqual([
			'articles',
			'testimonies'
		]);
	});

	it('treats a failed request as not known to be empty', () => {
		expect(emptyFrom({ articles: null, guides: null, testimonies: null })).toEqual([]);
	});
});
