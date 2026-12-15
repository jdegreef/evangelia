import { getFeaturedTestimony, listEntries, listTestimonies, listTopics } from '$lib/api';

export const load = async ({ fetch }) => {
	const [featured, testimonies, articles, guides, topics] = await Promise.all([
		getFeaturedTestimony(fetch),
		listTestimonies(fetch),
		listEntries(fetch, 'articles'),
		listEntries(fetch, 'guides'),
		listTopics(fetch)
	]);
	return {
		featured,
		testimonies: testimonies.filter((t) => t.slug !== featured?.slug).slice(0, 3),
		articles: articles.slice(0, 4),
		guides: guides.slice(0, 4),
		topics
	};
};
