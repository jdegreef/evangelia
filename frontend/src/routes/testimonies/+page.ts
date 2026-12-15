import { getFeaturedTestimony, listCollections, listTestimonies } from '$lib/api';

export const load = async ({ fetch }) => {
	const [testimonies, featured, collections] = await Promise.all([
		listTestimonies(fetch),
		getFeaturedTestimony(fetch),
		listCollections(fetch)
	]);
	return { testimonies, featured, collections };
};
