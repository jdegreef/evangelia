import { describe, expect, it } from 'vitest';
import { groupHits, isSearchShortcut } from './searchUi.svelte';

const key = (key: string, init: Partial<KeyboardEvent> = {}, tagName = 'BODY') =>
	({ key, metaKey: false, ctrlKey: false, altKey: false, target: { tagName, isContentEditable: false }, ...init }) as unknown as KeyboardEvent;

describe('isSearchShortcut', () => {
	it('opens on Ctrl-K and ⌘-K, even while typing', () => {
		expect(isSearchShortcut(key('k', { ctrlKey: true }))).toBe(true);
		expect(isSearchShortcut(key('K', { metaKey: true }, 'INPUT'))).toBe(true);
	});
	it('opens on "/" only outside fields', () => {
		expect(isSearchShortcut(key('/'))).toBe(true);
		expect(isSearchShortcut(key('/', {}, 'INPUT'))).toBe(false);
		expect(isSearchShortcut(key('/', {}, 'TEXTAREA'))).toBe(false);
	});
	it('ignores other keys', () => {
		expect(isSearchShortcut(key('k'))).toBe(false);
		expect(isSearchShortcut(key('/', { ctrlKey: true }))).toBe(false);
	});
});

describe('groupHits', () => {
	it('keeps rank order inside and across groups', () => {
		const h = (kind: string, title: string) => ({ kind, title, href: `/${title}/` });
		const grouped = groupHits([h('articles', 'a'), h('questions', 'q'), h('articles', 'b')]);
		expect(grouped.map((g) => [g.kind, g.hits.map((x) => x.title)])).toEqual([
			['articles', ['a', 'b']],
			['questions', ['q']]
		]);
	});
});
