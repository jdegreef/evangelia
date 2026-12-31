import { describe, expect, it } from 'vitest';
import { connectOpen } from './connect';

const answering = (body: unknown, status = 200) => (async () => new Response(JSON.stringify(body), { status })) as typeof fetch;

describe('connectOpen', () => {
	it('is open only in a language someone answers in', async () => {
		expect(await connectOpen('es', answering({ languages: ['en', 'es'] }))).toBe(true);
		expect(await connectOpen('fr', answering({ languages: ['en', 'es'] }))).toBe(false);
	});

	it('is closed when the API is off, older, or out of reach', async () => {
		expect(await connectOpen('en', answering({ languages: [] }))).toBe(false);
		expect(await connectOpen('en', answering({}))).toBe(false);
		expect(await connectOpen('en', answering({ languages: ['en'] }, 500))).toBe(false);
		expect(await connectOpen('en', (() => Promise.reject(new Error('down'))) as typeof fetch)).toBe(false);
	});
});
