import { describe, expect, it } from 'vitest';
import { HUBS, hubByKey, pick } from './hubs';

describe('audience hubs', () => {
	it('keeps the hub order and drops missing pieces', () => {
		const rows = [{ slug: 'b' }, { slug: 'a' }];
		expect(pick(['a', 'x', 'b'], rows).map((r) => r.slug)).toEqual(['a', 'b']);
	});
	it('has unique keys and finds each', () => {
		expect(new Set(HUBS.map((h) => h.key)).size).toBe(HUBS.length);
		expect(hubByKey('skeptics')?.key).toBe('skeptics');
		expect(hubByKey('nope')).toBeUndefined();
	});
});
