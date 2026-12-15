import { error } from '@sveltejs/kit';
import { getEntry, getPassages, listEntries } from './api';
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
		return {
			entry,
			passages: await getPassages(fetch, entry.passages),
			languages: entry.languages
		};
	};
