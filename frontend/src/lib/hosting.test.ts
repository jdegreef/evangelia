import { expect, it } from 'vitest';
import { readFileSync } from 'node:fs';

it('has no catch-all rewrite, which would send every inner page blank (docs/deploy.md)', () => {
	const blueprint = readFileSync(new URL('../../../render.yaml', import.meta.url), 'utf8');
	expect(blueprint).toContain('staticPublishPath: ./build');
	expect(blueprint).not.toMatch(/source: \/\*\s/);
});
