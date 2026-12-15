import { describe, expect, it } from 'vitest';
import { coverStyle } from './Cover.svelte';

describe('coverStyle', () => {
	it('is stable and within the cover set', () => {
		const a = coverStyle('sharing-your-faith');
		expect(coverStyle('sharing-your-faith')).toEqual(a);
		expect(a.tone).toBeGreaterThanOrEqual(0);
		expect(a.tone).toBeLessThan(6);
		expect(a.pattern).toBeLessThan(4);
	});
	it('gives the starter plans different cloths', () => {
		expect(coverStyle('first-steps').tone).not.toBe(coverStyle('meet-jesus').tone);
	});
});
