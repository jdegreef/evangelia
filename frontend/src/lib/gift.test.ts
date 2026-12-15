import { describe, expect, it } from 'vitest';
import { clean, decodeGift, encodeGift, giftUrl, isSitePath, NOTE_MAX } from './gift';

const gift = { path: '/es/questions/does-god-exist/', title: '¿Existe Dios?', from: 'Ana', note: 'Pensé en ti.\nUn abrazo' };

describe('gift links', () => {
	it('round-trips through the fragment, accents and newlines kept', () => {
		expect(decodeGift('#g=' + encodeGift(gift))).toEqual(gift);
	});

	it('builds the link on the gift page', () => {
		const url = giftUrl('https://evangelia.life', '/es/gift/', gift);
		expect(url.startsWith('https://evangelia.life/es/gift/#g=')).toBe(true);
		expect(decodeGift(new URL(url).hash)).toEqual(gift);
	});

	it('refuses pages off the site', () => {
		for (const p of ['//evil.example/', 'https://evil.example/', 'javascript:alert(1)', '/a/../b/', 'relative/']) {
			expect(isSitePath(p)).toBe(false);
			expect(decodeGift('#g=' + encodeGift({ ...gift, path: p }))).toBeNull();
		}
	});

	it('rejects junk and a missing title', () => {
		expect(decodeGift('')).toBeNull();
		expect(decodeGift('#g=%%%')).toBeNull();
		expect(decodeGift('#g=bm90IGpzb24')).toBeNull();
		expect(decodeGift('#g=' + encodeGift({ ...gift, title: '  ' }))).toBeNull();
	});

	it('cleans and caps the note', () => {
		expect(clean('a\u0000b   c', 10)).toBe('a b c');
		expect(clean('x'.repeat(500), NOTE_MAX, true)).toHaveLength(NOTE_MAX);
		expect(clean('a\n\n\n\nb', 10, true)).toBe('a\n\nb');
		expect(clean(42, 10)).toBe('');
	});
});
