import { describe, expect, it } from 'vitest';
import { parseStore } from './deviceProgress';

describe('device progress', () => {
	it('keeps only lessons with whole-number answers', () => {
		const raw = JSON.stringify({ 'en:c': { a: [1, 0], b: ['x'], c: 3 }, 'es:d': [], bad: null });
		expect(parseStore(raw)).toEqual({ 'en:c': { a: [1, 0] } });
		expect(parseStore('nope')).toEqual({});
		expect(parseStore('[1]')).toEqual({});
	});
});
