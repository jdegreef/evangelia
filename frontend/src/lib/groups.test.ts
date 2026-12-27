import { readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { ARTICLE_GROUPS, CONVERSATION_GROUPS, inGroups } from './groups';

const seed = (path: string) => new URL(`../../../backend/${path}/`, import.meta.url);
const slugs = (dir: URL, keep = (_: string) => true) =>
	readdirSync(dir)
		.filter((f) => f.endsWith('.md') && keep(readFileSync(new URL(f, dir), 'utf-8')))
		.map((f) => f.slice(0, -3))
		.sort();

describe('groups', () => {
	it('keeps the order given and puts the rest under more', () => {
		const rows = ['z', 'b', 'a'].map((slug) => ({ slug }));
		expect(inGroups({ one: ['a', 'b'], two: ['c'] }, rows)).toEqual([
			{ key: 'one', rows: [{ slug: 'a' }, { slug: 'b' }] },
			{ key: 'more', rows: [{ slug: 'z' }] }
		]);
	});
	it('sorts every bundled article and conversation guide', () => {
		expect(Object.values(ARTICLE_GROUPS).flat().sort()).toEqual(slugs(seed('content/seed/articles/en')));
		expect(Object.values(CONVERSATION_GROUPS).flat().sort()).toEqual(
			slugs(seed('share/seed/en'), (text) => /^kind: conversation$/m.test(text))
		);
	});
});
