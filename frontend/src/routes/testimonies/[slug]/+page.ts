import { error } from '@sveltejs/kit';
import { getPassages, getTestimony } from '$lib/api';

export const load = async ({ fetch, params }) => {
	const testimony = await getTestimony(fetch, params.slug);
	if (!testimony) error(404);
	const refs = [...new Set([testimony.key_verse, ...testimony.passages].filter(Boolean))];
	return {
		testimony,
		passages: await getPassages(fetch, refs),
		languages: testimony.languages
	};
};
