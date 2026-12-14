import { error } from '@sveltejs/kit';
import { getTopic } from '$lib/api';

export const load = async ({ fetch, params }) => {
	const topic = await getTopic(fetch, params.slug);
	if (!topic) error(404);
	return { topic, languages: topic.languages };
};
