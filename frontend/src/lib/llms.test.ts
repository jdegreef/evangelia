import { describe, expect, it } from 'vitest';
import { llmsTxt } from './llms';

describe('llms.txt', () => {
	const txt = llmsTxt('https://evangelia.life', [
		{
			code: 'en',
			name: 'English',
			rows: [
				{ kind: 'articles', title: 'The empty tomb', summary: 'Why it\nwas empty.', path: '/articles/empty-tomb/' },
				{ kind: 'questions', title: 'Does God exist?', summary: '', path: '/questions/does-god-exist/' },
				{ kind: 'novel', title: 'Other', summary: '', path: '/x/' }
			]
		},
		{ code: 'es', name: 'Español', rows: [{ kind: 'questions', title: '¿Existe Dios?', summary: 'Sí.', path: '/questions/existe/' }] },
		{ code: 'fr', name: 'Français', rows: [] }
	]);

	it('starts with the title and summary line', () => {
		expect(txt.startsWith('# Evangelia\n\n> ')).toBe(true);
	});

	it('lists questions before articles, with one-line summaries', () => {
		expect(txt.indexOf('Does God exist?')).toBeLessThan(txt.indexOf('The empty tomb'));
		expect(txt).toContain('- [The empty tomb](https://evangelia.life/articles/empty-tomb/): Why it was empty.');
		expect(txt).toContain('- [Does God exist?](https://evangelia.life/questions/does-god-exist/)\n');
	});

	it('prefixes other languages and skips empty ones', () => {
		expect(txt).toContain('## Español');
		expect(txt).toContain('(https://evangelia.life/es/questions/existe/): Sí.');
		expect(txt).not.toContain('Français');
		expect(txt).toContain('### novel');
	});
});
