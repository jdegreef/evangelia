import { describe, expect, it } from 'vitest';
import { applyFilters, embedUrl, filterOptions, NO_FILTERS, shareLinks } from './testimonies';
import type { TestimonySummary } from './types';

const t = (over: Partial<TestimonySummary>): TestimonySummary => ({
	slug: 's',
	language: 'en',
	title: 'T',
	summary: '',
	published_at: null,
	category: 'conversion',
	background: '',
	person_name: '',
	protect_identity: false,
	country: '',
	place: '',
	year: null,
	verification: 'self_reported',
	image_url: '',
	has_video: false,
	has_audio: false,
	featured_from: null,
	...over
});

describe('filters', () => {
	const list = [
		t({
			slug: 'a',
			background: 'muslim',
			country: 'EG',
			year: 1995,
			has_video: true
		}),
		t({ slug: 'b', country: 'CR', year: 2012 }),
		t({ slug: 'c', has_audio: true })
	];
	const slugs = (f: Partial<typeof NO_FILTERS>) => applyFilters(list, { ...NO_FILTERS, ...f }).map((x) => x.slug);

	it('narrows by each field', () => {
		expect(slugs({})).toEqual(['a', 'b', 'c']);
		expect(slugs({ background: 'muslim' })).toEqual(['a']);
		expect(slugs({ country: 'CR' })).toEqual(['b']);
		expect(slugs({ decade: '1990' })).toEqual(['a']);
		expect(slugs({ media: 'written' })).toEqual(['b']);
		expect(slugs({ media: 'audio' })).toEqual(['c']);
	});

	it('offers only values that are present', () => {
		const o = filterOptions(list);
		expect(o.backgrounds).toEqual(['muslim']);
		expect(o.countries).toEqual(['EG', 'CR']);
		expect(o.decades).toEqual([2010, 1990]);
		expect(o.media).toEqual(['video', 'audio', 'written']);
	});
});

describe('embedUrl', () => {
	it('embeds YouTube without cookies and Vimeo without tracking', () => {
		expect(embedUrl('https://www.youtube.com/watch?v=aqz-KE-bpKQ')).toBe(
			'https://www.youtube-nocookie.com/embed/aqz-KE-bpKQ'
		);
		expect(embedUrl('https://youtu.be/aqz-KE-bpKQ')).toBe('https://www.youtube-nocookie.com/embed/aqz-KE-bpKQ');
		expect(embedUrl('https://vimeo.com/12345')).toBe('https://player.vimeo.com/video/12345?dnt=1');
	});
	it('leaves other links alone', () => {
		expect(embedUrl('https://example.com/video.mp4')).toBeNull();
		expect(embedUrl('not a url')).toBeNull();
	});
});

describe('shareLinks', () => {
	it('puts the link in the WhatsApp text', () => {
		const [[name, href]] = shareLinks('https://evangelia.life/testimonies/a/', 'Read this');
		expect(name).toBe('WhatsApp');
		expect(decodeURIComponent(href)).toContain('Read this https://evangelia.life/testimonies/a/');
	});
});
