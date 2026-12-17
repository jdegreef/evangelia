import { error } from '@sveltejs/kit';
import { getResource } from '$lib/share';

export const load = async ({ fetch, params }) => {
	const resource = await getResource(fetch, params.slug);
	if (!resource || resource.kind !== 'verses') error(404);
	return { resource, languages: resource.languages };
};
