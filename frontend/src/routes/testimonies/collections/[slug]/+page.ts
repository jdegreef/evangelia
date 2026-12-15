import { error } from '@sveltejs/kit';
import { getCollection } from '$lib/api';

export const load = async ({ fetch, params }) => {
	const collection = await getCollection(fetch, params.slug);
	if (!collection) error(404);
	return { collection, languages: collection.languages };
};
