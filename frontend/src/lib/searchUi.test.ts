import { describe, expect, it } from 'vitest';
import { addRecent, groupHits, highlight, isSearchShortcut } from './searchUi.svelte';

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

describe('highlight', () => {
	it('marks each word of the query, ignoring case and accents', () => {
		const parts = highlight('Why does God allow suffering? Resurrección', 'suffering resureccion god');
		expect(parts.filter((p) => p.hit).map((p) => p.text)).toEqual(['God', 'suffering']);
		expect(highlight('La resurrección de Jesús', 'resurreccion').filter((p) => p.hit).map((p) => p.text)).toEqual([
			'resurrección'
		]);
	});
	it('keeps the whole text', () => {
		const text = 'Is Jesus in the Old Testament?';
		expect(
			highlight(text, 'jesus old')
				.map((p) => p.text)
				.join('')
		).toBe(text);
	});
	it('ignores one-letter words and an empty query', () => {
		expect(highlight('A b c', 'a')).toEqual([{ text: 'A b c', hit: false }]);
		expect(highlight('Text', '')).toEqual([{ text: 'Text', hit: false }]);
	});
});

describe('recent searches', () => {
	it('puts the newest first, without repeats, keeping five', () => {
		let list: string[] = [];
		for (const q of ['a1', 'b2', 'c3', 'd4', 'e5', 'f6', 'B2']) list = addRecent(list, q);
		expect(list).toEqual(['B2', 'f6', 'e5', 'd4', 'c3']);
		expect(addRecent(list, '  ')).toBe(list);
	});
});

describe('matchesAll', () => {
	it('needs every word, ignoring accents and case', async () => {
		const { matchesAll } = await import('./searchUi.svelte');
		expect(matchesAll('¿Existe Dios?', 'dios exíste')).toBe(true);
		expect(matchesAll('Does God exist?', 'god evil')).toBe(false);
		expect(matchesAll('Anything', '  ')).toBe(true);
	});
});
