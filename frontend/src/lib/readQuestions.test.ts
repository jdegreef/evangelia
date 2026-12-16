import { describe, expect, it } from 'vitest';
import { parseRead, withRead } from './readQuestions';

describe('read questions', () => {
	it('keeps only strings and survives bad data', () => {
		expect(parseRead(null)).toEqual([]);
		expect(parseRead('not json')).toEqual([]);
		expect(parseRead('{"a":1}')).toEqual([]);
		expect(parseRead('["a", 2, "b"]')).toEqual(['a', 'b']);
	});
	it('adds a slug once, most recent last', () => {
		expect(withRead(['a', 'b'], 'a')).toEqual(['b', 'a']);
		expect(withRead([], 'x')).toEqual(['x']);
	});
	it('keeps at most 500', () => {
		const many = Array.from({ length: 500 }, (_, i) => `q${i}`);
		const out = withRead(many, 'new');
		expect(out).toHaveLength(500);
		expect(out[0]).toBe('q1');
		expect(out.at(-1)).toBe('new');
	});
});
