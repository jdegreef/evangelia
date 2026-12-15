import { describe, expect, it } from 'vitest';
import { owbReadUrl, slideForKey, videoEmbedUrl } from './learnHelpers';

describe('videoEmbedUrl', () => {
	it('embeds YouTube links without tracking cookies', () => {
		const want = 'https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ';
		expect(videoEmbedUrl('https://www.youtube.com/watch?v=dQw4w9WgXcQ')).toBe(want);
		expect(videoEmbedUrl('https://youtu.be/dQw4w9WgXcQ')).toBe(want);
		expect(videoEmbedUrl('https://youtube.com/shorts/dQw4w9WgXcQ')).toBe(want);
	});
	it('embeds Vimeo links', () => {
		expect(videoEmbedUrl('https://vimeo.com/76979871')).toBe('https://player.vimeo.com/video/76979871');
	});
	it('refuses anything else', () => {
		expect(videoEmbedUrl('https://example.org/video.mp4')).toBeNull();
		expect(videoEmbedUrl('not a url')).toBeNull();
		expect(videoEmbedUrl('https://youtube.com/watch?v=<script>')).toBeNull();
	});
});

describe('owbReadUrl', () => {
	const site = 'https://openwordbible.org';
	it('links to the chapter, in the reader language', () => {
		expect(owbReadUrl('JHN.3.16-18', 'en', site)).toBe('https://openwordbible.org/read/JHN/3/');
		expect(owbReadUrl('1CO.15', 'es', site)).toBe('https://openwordbible.org/es/read/1CO/15/');
	});
});

describe('slideForKey', () => {
	it('moves within the deck', () => {
		expect(slideForKey('ArrowRight', 0, 3)).toBe(1);
		expect(slideForKey('ArrowRight', 2, 3)).toBe(2);
		expect(slideForKey('ArrowLeft', 0, 3)).toBe(0);
		expect(slideForKey('End', 0, 3)).toBe(2);
		expect(slideForKey('a', 1, 3)).toBeNull();
	});
});
