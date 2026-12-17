import { describe, expect, it } from 'vitest';
import { passageText, resourcePath, whatsappUrl, wrapLines } from './share';

describe('whatsappUrl', () => {
	it('sends the message and the link', () => {
		const url = whatsappUrl('Good news & more', 'https://evangelia.life/share/romans-road/');
		expect(url.startsWith('https://wa.me/?text=')).toBe(true);
		expect(decodeURIComponent(url.split('=')[1])).toBe(
			'Good news & more\nhttps://evangelia.life/share/romans-road/'
		);
	});
	it('sends only the link when there is no message', () => {
		expect(whatsappUrl('', 'https://x.test/')).toBe('https://wa.me/?text=https%3A%2F%2Fx.test%2F');
	});
});

describe('wrapLines', () => {
	const measure = (s: string) => s.length;
	it('fills each line up to the width', () => {
		expect(wrapLines('one two three four', 9, measure)).toEqual(['one two', 'three', 'four']);
	});
	it('gives a long word its own line', () => {
		expect(wrapLines('a extraordinarily b', 5, measure)).toEqual(['a', 'extraordinarily', 'b']);
	});
	it('is empty for no text', () => {
		expect(wrapLines('  ', 10, measure)).toEqual([]);
	});
});

describe('resourcePath', () => {
	it('puts next steps at its own page', () => {
		expect(resourcePath({ slug: 'next-steps', kind: 'next_steps' })).toBe('/next-steps/');
		expect(resourcePath({ slug: 'romans-road', kind: 'presentation' })).toBe('/share/romans-road/');
		expect(resourcePath({ slug: 'hope', kind: 'verses' })).toBe('/verses/hope/');
	});
});

describe('passageText', () => {
	it('joins the verses', () => {
		expect(
			passageText({
				ref: 'ROM.10.9-10',
				verses: [
					{ verse: 9, text: 'If you confess.' },
					{ verse: 10, text: 'For with the heart.' }
				]
			})
		).toBe('If you confess. For with the heart.');
	});
});
