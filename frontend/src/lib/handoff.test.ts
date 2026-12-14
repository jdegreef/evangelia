import { describe, expect, it } from 'vitest';
import { readHandoff } from './handoff';

describe('readHandoff', () => {
	it('reads the code and return path', () => {
		expect(readHandoff('#code=abc&to=/es/stories/')).toEqual({ code: 'abc', to: '/es/stories/' });
	});
	it('never returns to another site', () => {
		expect(readHandoff('#code=abc&to=https://evil.test/')?.to).toBe('/');
		expect(readHandoff('#code=abc&to=//evil.test/')?.to).toBe('/');
	});
	it('is null without a code', () => {
		expect(readHandoff('#to=/')).toBeNull();
	});
});
