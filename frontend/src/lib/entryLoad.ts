import { error } from '@sveltejs/kit';
import { getEntry, getPassages, listEntries } from './api';
import { glossaryTerms } from './glossaryLinks';
import type { Kind } from './types';

export const listLoader =
	(kind: Exclude<Kind, 'testimonies'>) =>
	async ({ fetch }: { fetch: typeof globalThis.fetch }) => ({
		entries: await listEntries(fetch, kind)
	});

export const detailLoader =
	(kind: Exclude<Kind, 'testimonies'>) =>
	async ({ fetch, params }: { fetch: typeof globalThis.fetch; params: { slug: string } }) => {
		const entry = await getEntry(fetch, kind, params.slug);
		if (!entry) error(404);
		const [passages, terms] = await Promise.all([getPassages(fetch, entry.passages), glossaryTerms(fetch)]);
		return { entry, passages, terms, languages: entry.languages };
	};
