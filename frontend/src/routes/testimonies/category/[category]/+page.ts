import { error } from '@sveltejs/kit';
import { listTestimonies } from '$lib/api';
import { CATEGORIES } from '$lib/testimonies';

export const entries = () => CATEGORIES.map(([category]) => ({ category }));

export const load = async ({ fetch, params }) => {
	if (!CATEGORIES.some(([c]) => c === params.category)) error(404);
	return {
		category: params.category,
		testimonies: await listTestimonies(fetch, { category: params.category })
	};
};
